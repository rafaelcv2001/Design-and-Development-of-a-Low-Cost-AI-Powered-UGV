"""Conducción autónoma del UGV
Rafael Coronel Varo

Programa de control del vehículo en modo manual y autónomo.
La Raspberry Pi 5 gestiona la cámara, los sensores ultrasónicos,
el mando Xbox y el accionamiento de los cuatro motores.
"""


# ===========================================================================
# 1. Bibliotecas y parámetros de funcionamiento
# ===========================================================================
# Los tiempos se expresan en segundos, las distancias en centímetros y las
# órdenes de motor como fracciones del PWM máximo.

import time
import os
import threading
import json
import faulthandler
from collections import deque
from statistics import median
from queue import Queue, Empty, Full
from pathlib import Path

# Raspberry Pi y motores
import board
import RPi.GPIO as GPIO
import cv2
from picamera2 import Picamera2
from adafruit_motorkit import MotorKit

# Visión artificial
from ultralytics import YOLO
from ultralytics.nn.autobackend import AutoBackend
from ultralytics.nn.backends.ncnn import NCNNBackend
from ultralytics.utils import YAML, nms, ops
from ultralytics.data.augment import LetterBox
from ultralytics.engine.results import Results
import numpy as np
import ncnn
import torch
import array
import glob
import select
import struct
from fcntl import ioctl

# Conducción
MAX_PWM = 0.8
TURN_PWM = 1.4
AUTO_TURN_PWM = 1.0  # Solo gira hacia delante el lado exterior en autónomo.
MANUAL_TURN_GAIN = 1.4
# Zona muerta de los ejes (fracción de recorrido útil del mando).
STEER_DEADZONE = 0.10
TRIGGER_DEADZONE = 0.12
# Valores que envían los gatillos en reposo y al pulsarlos a fondo.
RT_REST_RAW = -32767
LT_REST_RAW = -32767
RT_FULL_RAW = 32767
LT_FULL_RAW = 32767
REVERSE_PWM = 0.5
AUTO_FORWARD_PWM = 0.5
TURN_TIME_S = 0.75  # Duración de cada giro autónomo, tanto a izquierda como a derecha.

# Detección de obstáculos y retroceso
EMERGENCY_DIST_CM = 20.0  # El frontal frena a 20 cm o menos.
SIDE_SENSOR_THRESHOLD_RATIO = 0.50  # Laterales: 50 % del umbral frontal.
HYST_HIGH_CM = 2.0
ROLLING_WINDOW = 3
INVALID_DISTANCE_CM = 999.0  # Marca interna para una lectura no válida.
EMERGENCY_WAIT_S = 0.8
EMERGENCY_REV_S = 1
OBSTACLE_SIGN_WAIT_S = 7.0

# Cámara y ventana de vídeo
CAMERA_FPS = 30
AUTO_DISPLAY_FPS = 15
DISPLAY_QUEUE_MAXSIZE = 2
CAMERA_SIZE = 640
SHOW_CAMERA = True
WINDOW_NAME = 'UGV - Cámara y YOLO (RGB888)'

# El modelo local tiene prioridad sobre la poda fuerte de la carpeta de entrenamiento.
BASE = Path(__file__).resolve().parent
MODEL_PATH = BASE / 'modelos_podados' / 'fuerte_ncnn_model'
if not MODEL_PATH.exists():
    MODEL_PATH = (
        BASE.parent / 'Entrenamiento_IA_UGV - Rafael Coronel Varo'
        / '04_Poda_estructurada' / 'resultados_poda' / 'fuerte_20261107_141350'
        / 'reajuste' / 'weights' / 'best_ncnn_model'
    )

# Reconocimiento de señales
STOP_SIGN_WAIT_S = 3.0
CLASS_NAMES = {0: 'Arrow left', 1: 'Arrow right', 2: 'STOP', 3: 'Straight'}
CONF_THRES = 0.50
MIN_SIGN_AREA_RATIO = 0.01  # Fracción mínima del fotograma completo para actuar.
IOU_THRES = 0.45
IMG_SIZE = 640
NCNN_THREADS = int(os.environ.get("UGV_NCNN_THREADS", "3"))
V3_DIRECT_NCNN = os.environ.get("UGV_V3_DIRECT_NCNN", "1") == "1"
V3_VALIDATE_MASKS = os.environ.get("UGV_VALIDATE_MASKS", "0") == "1"
DETECTION_ZOOM = 1.5
SIGN_CONFIRM_FRAMES = 2
SIGN_PAUSE_S = 0.5  # Parada para confirmar la señal con imágenes nuevas.
SIGN_CLEAR_FRAMES = 3
SIGN_REARM_CLEAR_S = 1.0  # Ausencia continua antes de permitir otro giro por señal.
MAX_DET = 4


# ===========================================================================
# 2. Estado inicial, conexiones y colas de vídeo
# ===========================================================================
# La cámara usa colas separadas para que la pantalla no retrase la detección de señales.

stop_program = False

# Mando y modo de conducción
b_button_pressed_at = None
b_button_hold_lock = threading.Lock()
mode = 'manual'
manual_steer_x = 0
manual_rt = RT_REST_RAW
manual_lt = LT_REST_RAW
# Durante el cambio de modo, el UGV permanece detenido.
rb_pressed = False
rb_released_at = None
mode_transition_active = False
mode_transition_generation = 0
mode_transition_lock = threading.RLock()
controller_connected = False

# Frenado y espera de una señal después del retroceso
emergency_lock = threading.RLock()
emergency_recovery_running = False
emergency_recovery_cancelled = False
auto_obstacle_waiting = False
auto_obstacle_deadline = None
auto_obstacle_sign = None

# Pines de los sensores según la numeración BCM.
SENSORS_CONFIG = {
    # Orden sensor 1 / 2 / 3 del plano: izquierda / frente / derecha.
    'IZQ_135': {'trig': 17, 'echo': 27},  # físicos 11 y 13
    'FRENTE_90': {'trig': 22, 'echo': 23},  # físicos 15 y 16
    'DERECHA_45': {'trig': 24, 'echo': 25},  # físicos 18 y 22
}
X728_V25_RESERVED_GPIO = {5, 6, 12, 16, 20, 26}


def validate_sensor_pins():
    """Evita compartir una señal con la X728 o entre dos sensores."""
    used = []
    for pins in SENSORS_CONFIG.values():
        used.append(pins['trig'])
        used.append(pins['echo'])
    reserved = X728_V25_RESERVED_GPIO.intersection(used)
    if reserved:
        raise ValueError(f'GPIO reservados por X728 V2.5: {sorted(reserved)}')
    if len(used) != len(set(used)):
        raise ValueError('TRIG y ECHO deben usar GPIO distintos')


validate_sensor_pins()
latest_distances = {name: INVALID_DISTANCE_CM for name in SENSORS_CONFIG}

display_queue = Queue(maxsize=DISPLAY_QUEUE_MAXSIZE)
yolo_frame_queue = Queue(maxsize=1)


def put_latest(queue, item):
    """Inserta el dato más reciente y descarta el anterior si la cola está llena."""
    try:
        queue.put_nowait(item)
    except Full:
        try:
            queue.get_nowait()
        except Empty:
            pass
        try:
            queue.put_nowait(item)
        except Full:
            pass


# ===========================================================================
# 3. Medición de distancia y filtrado de los ultrasonidos
# ===========================================================================
# La duración del pulso ECHO incluye la ida y la vuelta del sonido.


class TimestampedEcho:
    def __init__(self, gpio, pin, lgpio_module=None):
        if lgpio_module is None:
            import lgpio as lgpio_module
        if getattr(gpio, '_chip', None) is None:
            raise RuntimeError('La medición de eco requiere rpi-lgpio en Raspberry Pi 5')
        self.pin = pin
        self.lock = threading.Lock()
        self.ready = threading.Event()
        self.active = False
        self.start_ns = None
        self.duration_ns = None
        # RPi.GPIO configura el pin y lgpio registra los flancos del pulso ECHO.
        gpio.add_event_detect(pin, gpio.BOTH)
        self.callback = lgpio_module.callback(
            gpio._chip, pin, lgpio_module.BOTH_EDGES, self._edge)

    def _edge(self, chip, pin, level, tick):
        with self.lock:
            if not self.active or tick < self.armed_ns:
                return
            if level == 1 and self.start_ns is None:
                self.start_ns = tick
            elif level == 0 and self.start_ns is not None and tick > self.start_ns:
                self.duration_ns = tick - self.start_ns
                self.active = False
                self.ready.set()

    def measure(self, trigger, timeout=0.05):
        with self.lock:
            self.ready.clear()
            self.start_ns = self.duration_ns = None
            self.armed_ns = time.monotonic_ns()
            self.active = True
        try:
            trigger()
            self.ready.wait(timeout)  # Espera al eco sin bloquear los demás hilos.
            with self.lock:
                duration = self.duration_ns
            # La mitad de 34 300 cm/s equivale a 17 150 cm/s. El reloj usa ns.
            if duration is None:
                return None
            return round(duration * 17150 / 1e9, 2)
        finally:
            with self.lock:
                self.active = False

    def close(self):
        with self.lock:
            self.active = False
        self.callback.cancel()


# El umbral de frenado es de 20 cm para el sensor frontal y de 10 cm para los laterales.
class UltrasonicSensor:
    def __init__(self, trig_pin, echo_pin, name):
        self.trig = trig_pin
        self.echo = echo_pin
        self.name = name
        ratio = SIDE_SENSOR_THRESHOLD_RATIO if name in ('IZQ_135', 'DERECHA_45') else 1.0
        self.emergency_dist_cm = EMERGENCY_DIST_CM * ratio
        self.samples = deque(maxlen=ROLLING_WINDOW)
        self.filtered_distance = INVALID_DISTANCE_CM
        self.pending = False
        self.hazard = False
        self.fault = True
        GPIO.setup(self.trig, GPIO.OUT)
        GPIO.setup(self.echo, GPIO.IN)
        GPIO.output(self.trig, False)
        self.echo_timer = TimestampedEcho(GPIO, self.echo)

    def _trigger(self):
        """Emite el pulso de disparo del HC-SR04."""
        GPIO.output(self.trig, False)
        time.sleep(0.000002)
        GPIO.output(self.trig, True)
        time.sleep(0.00001)
        GPIO.output(self.trig, False)

    def read_raw_distance(self):
        """Calcula la distancia con los instantes de subida y bajada de ECHO."""
        return self.echo_timer.measure(self._trigger)

    def update(self):
        """Filtra las lecturas y registra los avisos de proximidad."""
        raw = self.read_raw_distance()
        with mode_transition_lock, emergency_lock:
            if raw is None or not 0.0 <= raw <= 400.0:
                # El fallo solo anula los avisos de este sensor.
                self.samples.clear()
                self.filtered_distance = INVALID_DISTANCE_CM
                self.fault = True
                self.hazard = False
                self.pending = False
            else:
                self.fault = False
                self.samples.append(raw)
                self.filtered_distance = median(self.samples)

                # La lectura actual activa el aviso sin esperar a la mediana.
                if raw <= self.emergency_dist_cm:
                    self.hazard = True
                # El margen de 2 cm evita cambios repetidos cerca del umbral.
                elif self.filtered_distance > self.emergency_dist_cm + HYST_HIGH_CM:
                    self.hazard = False

                # Un obstáculo con el vehículo parado bloquea el avance.
                # Solo se inicia la recuperación si se estaba avanzando o girando.
                if (self.hazard and controller_connected and not mode_transition_active
                        and not emergency_recovery_running and not auto_obstacle_waiting
                        and drive.has_forward_command()):
                    self.pending = True

            latest_distances[self.name] = self.filtered_distance
            return self.filtered_distance, self.hazard


sensor_list = []


# ===========================================================================
# 4. Calibración y control de los cuatro motores
# ===========================================================================
# M1 y M2 están a la derecha y M3 y M4 a la izquierda.
# Para compensar las diferencias de velocidad en avance se toma como
# referencia la rueda más lenta. Un PWM de 0 frena y None deja la rueda libre.

DIR_M1, DIR_M2, DIR_M3, DIR_M4 = 1, 1, 1, 1
# Vueltas/s medidas con PWM=1 y ruedas sin carga, en orden de salida MotorKit.
MOTOR_FORWARD_RPS = (
    36 / 11.45,  # M1: trasera derecha.
    37 / 9.92,   # M2: delantera derecha.
    36 / 9.85,   # M3: trasera izquierda.
    30 / 9.92,   # M4: delantera izquierda (referencia más lenta).
)
MOTOR_REFERENCE_RPS = min(MOTOR_FORWARD_RPS)
MOTOR_FORWARD_GAINS = tuple(MOTOR_REFERENCE_RPS / speed for speed in MOTOR_FORWARD_RPS)
if not 0.0 < AUTO_TURN_PWM <= 1.0:
    raise ValueError('AUTO_TURN_PWM debe estar entre 0 (excluido) y 1')


class UGVDrive:
    def __init__(self):
        self.kit = MotorKit(i2c=board.I2C())
        self.lock = threading.Lock()
        self._applied_pwm = None
        self.motor_writes = 0
        self.io_pending = None
        self.io_last_ms = 0.0
        self.io_last_error = None
        self.stop_all()

    def motor_pwm(self, value, index):
        """Convierte la orden de un lado en la consigna de una rueda."""
        if value is None:
            return None  # Rueda libre. Un cero, en cambio, la frenaría.

        value = max(-1.0, min(1.0, value))
        if value > 0:
            # La calibración en vacío solo se hizo en el sentido de avance.
            value *= MOTOR_FORWARD_GAINS[index]
        directions = (DIR_M1, DIR_M2, DIR_M3, DIR_M4)
        return value * directions[index]

    def _write_pwm(self, values):
        """El PCA9685 mantiene el PWM. Solo se escriben los canales que cambian."""
        global stop_program
        previous = self._applied_pwm
        if previous == values:
            return
        started = time.monotonic()
        self.io_pending = (started, values)
        try:
            for i, value in enumerate(values):
                if previous is None or previous[i] != value:
                    getattr(self.kit, f'motor{i + 1}').throttle = value
                    self.motor_writes += 1
        except Exception as exc:
            # Una escritura parcial puede dejar una rueda en movimiento.
            # Bloquear órdenes nuevas e intentar parar cada motor por separado.
            stop_program = True
            self._applied_pwm = None
            self.io_last_error = f'{type(exc).__name__}: {exc}'
            for i in range(1, 5):
                try:
                    getattr(self.kit, f'motor{i}').throttle = 0.0
                    self.motor_writes += 1
                except Exception as error:
                    print(f'[MOTORES] No se pudo confirmar la parada de M{i}: {error}', flush=True)
            print(f'[MOTORES] Error I2C: {self.io_last_error}; PWM solicitado={values}', flush=True)
            raise
        else:
            self._applied_pwm = values
            self.io_last_error = None
        finally:
            self.io_last_ms = (time.monotonic() - started) * 1000
            self.io_pending = None

    def has_forward_command(self):
        """Durante un giro basta con que avance uno de los dos lados."""
        right, left, _ = self.last_command
        if right is not None and right > 0:
            return True
        if left is not None and left > 0:
            return True
        return False

    def set_sides(self, right_pwm, left_pwm, source):
        """Aplica PWM solo si el modo y el estado de seguridad lo permiten."""
        with mode_transition_lock, self.lock:
            allowed = (not stop_program and not mode_transition_active
                       and controller_connected)
            if source not in ('manual', 'recovery', 'auto_start', 'auto_action'):
                raise ValueError(f'Fuente de movimiento desconocida: {source}')
            if source != 'recovery' and emergency_recovery_running:
                return  # La recuperación es la única propietaria de los motores.
            if source == 'manual':
                allowed &= mode == 'manual'
                if get_emergency():
                    allowed &= left_pwm <= 0 and right_pwm <= 0
            elif source == 'recovery':
                allowed &= (emergency_recovery_running
                            and not emergency_recovery_cancelled
                            and left_pwm <= 0 and right_pwm <= 0)
            elif source in ('auto_start', 'auto_action'):
                allowed &= (mode == 'autonomous' and rb_pressed and not get_emergency()
                            and not auto_obstacle_waiting)
            if not allowed:
                left_pwm = right_pwm = 0
            # Cada rueda tiene su propio factor de calibración.
            pwm = (
                self.motor_pwm(right_pwm, 0),
                self.motor_pwm(right_pwm, 1),
                self.motor_pwm(left_pwm, 2),
                self.motor_pwm(left_pwm, 3),
            )
            self._write_pwm(pwm)
            self.last_command = (right_pwm, left_pwm, source)

    def stop_all(self):
        """Ordena frenar los cuatro motores sin intercalar otras órdenes."""
        with self.lock:
            self._write_pwm((0.0, 0.0, 0.0, 0.0))
            self.last_command = (0.0, 0.0, 'stop')


drive = None


def initialize_hardware():
    global drive
    GPIO.setmode(GPIO.BCM)
    GPIO.setwarnings(False)
    drive = UGVDrive()  # Primero detener motores; después registrar los ecos.
    for name, cfg in SENSORS_CONFIG.items():
        sensor_list.append(UltrasonicSensor(cfg['trig'], cfg['echo'], name))


# ===========================================================================
# 5. Frenado y retroceso ante obstáculos
# ===========================================================================
# Un aviso de cualquiera de los tres sensores puede interrumpir un giro.
# Durante la recuperación solo este bloque puede ordenar el retroceso.
# El mismo obstáculo no dispara otra maniobra mientras siga el aviso.


def get_emergency():
    with emergency_lock:
        return any(sensor.hazard or sensor.pending for sensor in sensor_list)


def clear_pending_emergency():
    with emergency_lock:
        for sensor in sensor_list:
            sensor.pending = False


def ultrasonic_loop():
    """Cada sensor publica su medida y su aviso en cuanto recibe el eco."""
    global stop_program
    try:
        while not stop_program:
            for sensor in sensor_list:
                sensor.update()
            time.sleep(0.01)
    except Exception:
        stop_program = True
        drive.stop_all()
        raise


def reset_obstacle_wait():
    """Limpia la espera con mode_transition_lock adquirido por el llamador."""
    global auto_obstacle_waiting, auto_obstacle_deadline, auto_obstacle_sign
    auto_obstacle_waiting = False
    auto_obstacle_deadline = None
    auto_obstacle_sign = None


def wait_for_obstacle_command():
    """Espera hasta 7 s para recibir una señal. Si llega a tiempo, espera
    a que desaparezca el peligro antes de ejecutar la maniobra.
    """
    while not stop_program:
        with mode_transition_lock:
            if (mode != 'autonomous' or mode_transition_active
                    or not controller_connected or not auto_obstacle_waiting):
                return
            if auto_obstacle_sign is not None:
                # Una señal recibida a tiempo se conserva hasta que sea seguro mover.
                if (not get_emergency()
                        and schedule_sign_action(auto_obstacle_sign, after_obstacle=True)):
                    return
            elif time.monotonic() >= auto_obstacle_deadline:
                reset_to_manual()
                print(f'[MODO] Manual activado: {OBSTACLE_SIGN_WAIT_S:g} s sin señal tras el obstáculo.')
                return
        time.sleep(0.02)


def start_recovery():
    """Reserva los motores y devuelve el modo en el que apareció el obstáculo."""
    global emergency_recovery_running, emergency_recovery_cancelled, auto_obstacle_waiting
    with mode_transition_lock, emergency_lock:
        moving_alert = any(sensor.pending for sensor in sensor_list)
        clear_pending_emergency()
        if not moving_alert or not controller_connected or mode_transition_active:
            return None

        recovery_mode = mode
        emergency_recovery_running = True
        emergency_recovery_cancelled = False
        reset_obstacle_wait()
        auto_obstacle_waiting = recovery_mode == 'autonomous'
        return recovery_mode


def recovery_allowed(recovery_mode):
    if stop_program or mode_transition_active or emergency_recovery_cancelled:
        return False
    return controller_connected and mode == recovery_mode


def brake_and_reverse(recovery_mode):
    """Frena y retrocede una sola vez por aviso, tanto en manual como en autónomo."""
    global emergency_recovery_running, auto_obstacle_deadline
    try:
        drive.stop_all()
        # Completar cada fase aunque el eco desaparezca o el obstáculo
        # salga del umbral. Modo, desconexión y cierre sí cancelan.
        for duration, pwm in ((EMERGENCY_WAIT_S, 0.0),
                              (EMERGENCY_REV_S, -REVERSE_PWM)):
            deadline = time.monotonic() + duration
            while recovery_allowed(recovery_mode):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                drive.set_sides(pwm, pwm, 'recovery')
                time.sleep(min(0.02, remaining))
            if not recovery_allowed(recovery_mode):
                break
    finally:
        with mode_transition_lock:
            drive.stop_all()
            emergency_recovery_running = False
            if auto_obstacle_waiting and recovery_allowed(recovery_mode):
                auto_obstacle_deadline = time.monotonic() + OBSTACLE_SIGN_WAIT_S
            else:
                reset_obstacle_wait()


def emergency_recovery_loop():
    global stop_program
    try:
        while not stop_program:
            recovery_mode = start_recovery()
            if recovery_mode is None:
                time.sleep(0.02)
                continue

            brake_and_reverse(recovery_mode)
            if auto_obstacle_waiting and auto_obstacle_deadline is not None:
                print(f'[AUTO] Obstáculo: retroceso terminado, esperando señal o mando durante {OBSTACLE_SIGN_WAIT_S:g} s.')
                wait_for_obstacle_command()
    except Exception:
        stop_program = True
        drive.stop_all()
        raise


# ===========================================================================
# 6. Mando Xbox y selección del modo de conducción
# ===========================================================================
# LS controla la dirección, RT el avance y LT el retroceso.
# RB + X cambia de modo tras 1 s de parada. Mantener B durante 3 s cierra el programa.


class XboxController:
    """Lee el mando Xbox y actualiza las órdenes de conducción."""

    def __init__(self, interface=None):
        self.interface = interface

    def _open(self):
        """Comprueba el nombre del mando y los códigos de sus ejes y botones."""
        if self.interface:
            paths = [self.interface]
        else:
            paths = sorted(glob.glob('/dev/input/js*'))

        for path in paths:
            fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
            try:
                name = bytearray(128)
                ioctl(fd, 0x80806A13, name)
                label = name.split(b'\0', 1)[0].decode(errors='replace')
                if 'xbox' not in label.lower() and 'x-box' not in label.lower():
                    os.close(fd)
                    continue
                axes = array.array('B', [0] * 64)
                buttons = array.array('H', [0] * 512)
                ioctl(fd, 0x80406A32, axes)
                ioctl(fd, 0x84006A34, buttons)
                if not {0, 2, 5}.issubset(axes) and not {0, 9, 10}.issubset(axes):
                    raise RuntimeError(f'Ejes Xbox no reconocidos: {label}')
                if not {305, 307, 311}.issubset(buttons):
                    raise RuntimeError(f'Botones Xbox no reconocidos: {label}')
                print(f'[XBOX] {label}: {path}; RB + X cambia modo; B (3 s) cierra')
                return fd, axes, buttons
            except BaseException:
                os.close(fd)
                raise
        return None

    def dispatch(self, value, kind, number, axes, buttons):
        # Linux marca los eventos iniciales con el bit 0x80.
        initial = bool(kind & 0x80)
        kind &= 0x7f
        if kind == 2:
            code = axes[number]
            value = max(-32767, value)
            # Según el controlador de Linux, los gatillos usan ejes distintos.
            if 9 in axes and 10 in axes:
                rt, lt = 9, 10
            else:
                rt, lt = 5, 2

            if code == 0:
                self.on_LS_x(value)
            elif code == rt:
                recorrido = (value + 32767) * (RT_FULL_RAW + 32767)
                self.on_RT_press(round(-32767 + recorrido / 65534))
            elif code == lt:
                self.on_LT_press(value)

        elif kind == 1 and not initial:
            button = buttons[number]
            if button == 311:
                if value:
                    self.on_RB_press()
                else:
                    self.on_RB_release()
            elif button == 307 and value:
                self.on_X_press()
            elif button == 305:
                if value:
                    self.on_B_press()
                else:
                    self.on_B_release()

    def listen(self, timeout=60):
        deadline = time.monotonic() + timeout
        device = None
        while not stop_program and time.monotonic() < deadline:
            device = self._open()
            if device:
                break
            time.sleep(0.2)
        if device is None:
            return
        fd, axes, buttons = device
        try:
            on_connect()
            while not stop_program:
                if not select.select([fd], [], [], 0.2)[0]:
                    continue
                data = os.read(fd, 8)
                if len(data) != 8:
                    raise ConnectionError('Xbox desconectado')
                _, value, kind, number = struct.unpack('IhBB', data)
                self.dispatch(value, kind, number, axes, buttons)
        finally:
            try:
                self.on_B_release()
                on_disconnect()
            finally:
                os.close(fd)

    def on_LS_x(self, value):
        # Negativo hacia la izquierda, cero en reposo y positivo hacia la derecha.
        global manual_steer_x
        manual_steer_x = value

    def on_RT_press(self, value):
        global manual_rt
        manual_rt = value

    def on_LT_press(self, value):
        global manual_lt
        manual_lt = value

    def on_RB_press(self):
        global rb_pressed, rb_released_at
        with mode_transition_lock:
            rb_released_at = None
            rb_pressed = True

    def on_RB_release(self):
        global rb_pressed, rb_released_at
        with mode_transition_lock:
            if rb_pressed:
                rb_released_at = time.monotonic()
            rb_pressed = False
            # Al soltar RB durante la entrada en autónomo se cancela la transición.
            if mode == 'manual' and mode_transition_active:
                reset_to_manual()

    def _change_mode(self, new_mode):
        """Detiene primero y espera sin bloquear la entrada del mando ni otros hilos."""
        global mode_transition_active, mode_transition_generation
        global emergency_recovery_cancelled
        with mode_transition_lock:
            if mode == new_mode or mode_transition_active or not controller_connected or stop_program:
                return
            if new_mode == 'autonomous' and not rb_pressed:
                return
            mode_transition_active = True
            mode_transition_generation += 1
            clear_pending_emergency()  # Descartar avisos pendientes del modo anterior.
            drive.stop_all()
            generation = mode_transition_generation
            emergency_recovery_cancelled = True
            reset_obstacle_wait()

        # Cada cambio tiene un número. Si se cancela durante la espera,
        # el hilo antiguo ya no puede poner el vehículo en marcha.
        thread = threading.Thread(
            target=self.finish_transition,
            args=(new_mode, generation),
            daemon=True,
            name='CambioModo',
        )
        thread.start()

    def finish_transition(self, new_mode, generation):
        global mode, mode_transition_active, stop_program
        try:
            time.sleep(1.0)
            with mode_transition_lock:
                if generation != mode_transition_generation:
                    return
                if stop_program or not controller_connected:
                    return
                if new_mode == 'autonomous' and not rb_pressed:
                    reset_to_manual()
                    return
                mode = new_mode
                mode_transition_active = False
                if mode == 'autonomous':
                    drive.set_sides(AUTO_FORWARD_PWM, AUTO_FORWARD_PWM, 'auto_start')
            print(f"[MODO] {'Autónomo' if new_mode == 'autonomous' else 'Manual'} activado")
        except Exception:
            stop_program = True
            raise
        finally:
            with mode_transition_lock:
                if generation == mode_transition_generation:
                    mode_transition_active = False

    def on_X_press(self):
        with mode_transition_lock:
            rb_held = rb_pressed
            target_mode = ('manual' if mode == 'autonomous' else 'autonomous')
        if rb_held:
            self._change_mode(target_mode)
        else:
            print('[MODO] Mantén RB y pulsa X para cambiar de modo.')

    def on_B_press(self):
        global b_button_pressed_at
        with b_button_hold_lock:
            if b_button_pressed_at is not None:
                return
            b_button_pressed_at = time.monotonic()
            press_time = b_button_pressed_at
        threading.Thread(target=self._close_after_b_button_hold,
                         args=(press_time,), daemon=True,
                         name='BShutdown').start()

    def on_B_release(self):
        global b_button_pressed_at
        with b_button_hold_lock:
            b_button_pressed_at = None

    def _close_after_b_button_hold(self, press_time):
        """Solicita el cierre si B continúa pulsado después de tres segundos."""
        global stop_program
        time.sleep(3.0)
        with b_button_hold_lock:
            held_continuously = b_button_pressed_at == press_time
        if held_continuously and not stop_program:
            print('[SALIDA] B mantenido 3 s; apagando programa completo.')
            stop_program = True
            drive.stop_all()


# ===========================================================================
# 7. Conducción manual y supervisión de RB
# ===========================================================================
# La diferencia entre los gatillos determina el sentido de marcha.
# El joystick modifica la consigna de cada lado.


def trigger_to_normalized(raw_value, rest_raw, full_raw):
    if full_raw <= rest_raw:
        raise ValueError('El valor máximo del gatillo debe superar al reposo')
    normalized = max(0.0, min(1.0, (raw_value - rest_raw) /
                              (full_raw - rest_raw)))
    if normalized <= TRIGGER_DEADZONE:
        return 0.0
    return (normalized - TRIGGER_DEADZONE) / (1.0 - TRIGGER_DEADZONE)


def steering_to_normalized(raw_value):
    value = max(-32767, min(32767, raw_value))
    normalized = value / 32767.0
    if abs(normalized) <= STEER_DEADZONE:
        return 0.0
    steer = (abs(normalized) - STEER_DEADZONE) / (1.0 - STEER_DEADZONE)
    if normalized < 0:
        return -steer
    return steer


def compute_skid_pwm(steer_raw, rt_raw, lt_raw):
    """Combina aceleración y giro y devuelve el PWM de ambos lados.

    El joystick no mueve el UGV si ambos gatillos están en reposo. Con un
    gatillo pulsado, el lado interior puede invertir su giro para pivotar.
    """
    steer = steering_to_normalized(steer_raw)

    forward = trigger_to_normalized(rt_raw, RT_REST_RAW, RT_FULL_RAW)
    backward = trigger_to_normalized(lt_raw, LT_REST_RAW, LT_FULL_RAW)

    throttle = forward - backward
    throttle = max(-1.0, min(1.0, throttle))

    # Si el giro es positivo, el lado derecho recibe una consigna menor.
    base = throttle * MAX_PWM
    turn = abs(throttle) * steer * TURN_PWM * MANUAL_TURN_GAIN
    right = max(-1.0, min(1.0, base - turn))
    left = max(-1.0, min(1.0, base + turn))
    return right, left

# En manual, un obstáculo bloquea el avance y permite retroceder.
def manual_drive_loop():
    while not stop_program:
        with mode_transition_lock:
            # Volver a manual si RB lleva 1,5 segundos suelto.
            if (mode == 'autonomous' and rb_released_at is not None
                    and time.monotonic() - rb_released_at >= 1.5):
                reset_to_manual()
                print('[MODO] Manual activado: RB suelto durante 1.5 s.')
            if mode == "manual" and controller_connected and not emergency_recovery_running:
                right, left = compute_skid_pwm(manual_steer_x, manual_rt, manual_lt)
                drive.set_sides(right, left, 'manual')

        time.sleep(0.01)


# ===========================================================================
# 8. Maniobras de conducción autónoma
# ===========================================================================
# En cada giro avanzan las ruedas exteriores y las interiores quedan libres.
# Al terminar el giro se frena. Un STOP mantiene el UGV parado durante 3 s.


def action_interrupted():
    """Un giro o una espera deben terminar si cambia el modo o hay peligro."""
    if stop_program or mode != 'autonomous' or mode_transition_active:
        return True
    if not controller_connected or get_emergency():
        return True
    return emergency_recovery_running or auto_obstacle_waiting


def wait_for_action(seconds):
    """Espera interrumpible cuando se abandona el modo autónomo o hay peligro."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if action_interrupted():
            return False
        time.sleep(max(0.0, min(0.02, end - time.monotonic())))
    return True


def stop_autonomous_action():
    """Una maniobra interrumpida nunca puede detener el retroceso de seguridad."""
    with mode_transition_lock:
        if mode == 'autonomous' and not emergency_recovery_running:
            drive.stop_all()


def turn_timed(direction):
    with mode_transition_lock:
        if action_interrupted():
            return False
    duration = TURN_TIME_S
    label = 'izquierda' if direction > 0 else 'derecha'
    started = None
    completed = False
    try:
        print(f'[GIRO] Inicio {label}; duración objetivo={duration:.3f} s', flush=True)
        started = time.monotonic()
        if direction > 0:
            drive.set_sides(AUTO_TURN_PWM, None, 'auto_action')
        else:
            drive.set_sides(None, AUTO_TURN_PWM, 'auto_action')
        completed = wait_for_action(duration)
        return completed
    finally:
        stop_autonomous_action()
        if started is not None:
            elapsed = time.monotonic() - started
            status = 'completado' if completed else 'interrumpido'
            print(f'[GIRO] Fin {label}; tiempo de orden y parada={elapsed:.3f} s; '
                  f'objetivo={duration:.3f} s; {status}', flush=True)


def stop_for_sign():
    # La espera se interrumpe si cambia el modo o se detecta un obstáculo.
    with mode_transition_lock:
        generation = mode_transition_generation
        stop_autonomous_action()
    if not wait_for_action(STOP_SIGN_WAIT_S):
        return

    # El avance requiere la misma sesión de conducción y RB pulsado.
    with mode_transition_lock:
        if generation != mode_transition_generation or mode != 'autonomous':
            return
        if stop_program or mode_transition_active or not controller_connected or not rb_pressed:
            return
        if emergency_recovery_running or auto_obstacle_waiting or get_emergency():
            return
        drive.set_sides(AUTO_FORWARD_PWM, AUTO_FORWARD_PWM, 'auto_action')

# Cada maniobra se ejecuta en otro hilo para que YOLO siga procesando imágenes.
# El bloqueo impide iniciar dos maniobras simultáneas.
sign_action_lock = threading.Lock()
sign_action_running = False
sign_action_finished_at = 0.0


def run_sign_action(label):
    global sign_action_running, sign_action_finished_at
    try:
        if label in ("Arrow left", "Arrow right"):
            turn_timed(1 if label == "Arrow left" else -1)
        elif label == "STOP":
            stop_for_sign()
        elif label == "Straight" and not get_emergency():
            # Basta una orden. No se repite tras una parada por seguridad.
            drive.set_sides(AUTO_FORWARD_PWM, AUTO_FORWARD_PWM, 'auto_action')
    finally:
        with mode_transition_lock, sign_action_lock:
            sign_action_finished_at = time.monotonic()
            sign_action_running = False


def schedule_sign_action(label, after_obstacle=False):
    global sign_action_running
    with mode_transition_lock:
        if (stop_program or not rb_pressed or mode != 'autonomous' or mode_transition_active
                or not controller_connected or get_emergency()
                or emergency_recovery_running
                or (auto_obstacle_waiting and not after_obstacle)):
            return False
        with sign_action_lock:
            if sign_action_running:
                return False
            sign_action_running = True
            if after_obstacle:
                reset_obstacle_wait()
        threading.Thread(target=run_sign_action, args=(label,), daemon=True,
                         name="AccionSenal").start()
    return True


# ===========================================================================
# 9. Carga del modelo y detección con NCNN
# ===========================================================================
# Por defecto se usa NCNN directo. Ambas opciones cargan el mismo modelo.


def load_model(model_dir: Path):
    if not model_dir.is_dir():
        raise FileNotFoundError(f"No existe la carpeta del modelo: {model_dir}")
    if V3_DIRECT_NCNN:
        return DirectBoxesNCNN(model_dir, NCNN_THREADS, validate_masks=V3_VALIDATE_MASKS)
    return load_yolo_ncnn(model_dir, NCNN_THREADS)


def create_network(threads):
    """Configura la CPU antes de cargar los parámetros y los pesos de NCNN."""
    net = ncnn.Net()
    net.opt.use_vulkan_compute = False
    net.opt.num_threads = threads
    net.opt.openmp_blocktime = 0
    return net


_BACKEND_LOCK = threading.Lock()


def load_yolo_ncnn(model_dir: Path, threads: int) -> YOLO:
    if not 1 <= threads <= 4:
        raise ValueError('NCNN debe usar entre 1 y 4 hilos')
    if not model_dir.is_dir():
        raise FileNotFoundError(model_dir)

    # Solo se utiliza con UGV_V3_DIRECT_NCNN=0. Ultralytics crea la red
    # durante la primera predicción. Aquí se fija el número de hilos antes
    # de cargarla y después se recupera el comportamiento de la biblioteca.
    class ConfiguredNCNNBackend(NCNNBackend):
        def load_model(self, weight):
            self.pyncnn = ncnn
            self.net = create_network(threads)
            p = Path(weight)
            if not p.is_file():
                p = next(p.glob('*.param'))
            if self.net.load_param(str(p)) != 0:
                raise RuntimeError(f'NCNN could not load {p}')
            if self.net.load_model(str(p.with_suffix('.bin'))) != 0:
                raise RuntimeError(f'NCNN could not load {p.with_suffix(".bin")}')
            metadata = p.parent / 'metadata.yaml'
            if metadata.exists():
                self.apply_metadata(YAML.load(metadata))

    with _BACKEND_LOCK:
        default = AutoBackend._BACKEND_MAP['ncnn']
        AutoBackend._BACKEND_MAP['ncnn'] = ConfiguredNCNNBackend
        try:
            model = YOLO(str(model_dir), task='segment')
            model.predict(np.zeros((640, 640, 3), dtype=np.uint8), imgsz=640,
                          conf=0.40, iou=0.45, max_det=4, retina_masks=False,
                          device='cpu', verbose=False, save=False)
        finally:
            AutoBackend._BACKEND_MAP['ncnn'] = default
    actual = model.predictor.model.backend.net.opt.num_threads
    if actual != threads:
        raise RuntimeError(f'NCNN threads: expected {threads}, got {actual}')
    return model


class DirectBoxesNCNN:
    def __init__(self, model_dir: Path, threads: int = 3, validate_masks: bool = False):
        if not 1 <= threads <= 4:
            raise ValueError('NCNN debe usar entre 1 y 4 hilos')
        model_dir = Path(model_dir)
        self.net = create_network(threads)
        metadata = YAML.load(model_dir / 'metadata.yaml')
        if metadata.get('imgsz') != [640, 640] or metadata.get('task') != 'segment':
            raise ValueError('Se necesita un modelo de segmentación de 640 × 640')
        if self.net.load_param(str(model_dir / 'model.ncnn.param')) != 0:
            raise RuntimeError('No se pudieron cargar los parámetros de NCNN')
        if self.net.load_model(str(model_dir / 'model.ncnn.bin')) != 0:
            raise RuntimeError('No se pudieron cargar los pesos de NCNN')
        self.letterbox = LetterBox(new_shape=(640, 640), auto=False, stride=32)
        self.names = metadata['names']
        self.validate_masks = validate_masks
        self.last_profile = {}
        self.boxes_blob = self.find_boxes_output(model_dir)

    def find_boxes_output(self, model_dir):
        output = 'out0'
        # La salida out0 combina las cajas, las clases y los datos de las máscaras.
        # Si solo se necesitan cajas y clases, se puede omitir el cálculo de las máscaras.
        for line in (model_dir / 'model.ncnn.param').read_text().splitlines():
            fields = line.split()
            if (len(fields) >= 8 and fields[0] == 'Concat'
                    and fields[2:4] == ['2', '1'] and fields[6] == 'out0'
                    and '0=0' in fields[7:]):
                output = fields[4]
        return output


    def suppress(self, out0, conf, iou, max_det):   #limpia las detecciones
        pred = torch.from_numpy(np.ascontiguousarray(out0[None]))
        return nms.non_max_suppression(pred, conf, iou, max_det=max_det, nc=4)[0]

    def prepare_image(self, source):
        """Ajusta el tamaño sin deformar la imagen y prepara los valores de color."""
        if source.ndim != 3 or source.shape[2] != 3 or source.dtype != np.uint8:
            raise ValueError('Se requiere una imagen de tres canales de tipo uint8')
        padded = self.letterbox(image=source)
        # NCNN convierte la imagen de BGR a RGB y normaliza los valores entre 0 y 1.
        padded = np.ascontiguousarray(padded)
        mat = ncnn.Mat.from_pixels(padded, ncnn.Mat.PixelType.PIXEL_BGR2RGB,
                                   padded.shape[1], padded.shape[0])
        mat.substract_mean_normalize([], [1 / 255.0] * 3)
        return mat

    def read_output(self, extractor, name):
        """Lee una salida de la red y mide el tiempo que ha necesitado."""
        start = time.perf_counter()
        status, output = extractor.extract(name)
        elapsed = time.perf_counter() - start
        if status != 0:
            raise RuntimeError(f'No se pudo leer la salida {name} de NCNN')
        return output, elapsed

    def detect_boxes(self, extractor, name, conf, iou, max_det):
        output, network_s = self.read_output(extractor, name)
        raw_boxes = np.array(output, copy=True)
        if name != 'out0' and raw_boxes.shape[0] != 8:
            raise RuntimeError('Se esperaban cuatro coordenadas y cuatro clases')

        # Una misma señal puede generar varias cajas. NMS conserva la de
        # mayor confianza cuando se solapan en exceso las de la misma clase.
        start = time.perf_counter()
        boxes = self.suppress(raw_boxes, conf, iou, max_det)
        return boxes, network_s, time.perf_counter() - start

    def filter_masks(self, extractor, boxes):
        """Opción de comprobación. Descarta las cajas con una máscara vacía."""
        prototypes, network_s = self.read_output(extractor, 'out1')
        start = time.perf_counter()
        proto = torch.from_numpy(np.array(prototypes, copy=True))
        masks = ops.process_mask(proto, boxes[:, 6:], boxes[:, :4],
                                 (640, 640), upsample=True)
        boxes = boxes[masks.amax((-2, -1)) > 0]
        return boxes, network_s, time.perf_counter() - start

    def predict(self, *, source, imgsz=640, conf=0.40, iou=0.45, max_det=4,
                retina_masks=False, device='cpu', verbose=False, **kwargs):
        """Acepta los mismos argumentos que la llamada a YOLO en este programa."""
        if (imgsz, device, retina_masks) != (640, 'cpu', False):
            raise ValueError('El modelo requiere imágenes de 640 × 640 y ejecución en CPU')

        started = time.perf_counter()
        mat = self.prepare_image(source)
        preprocessed = time.perf_counter()
        mask_s = 0.0

        with self.net.create_extractor() as extractor:
            if extractor.input('in0', mat) != 0:
                raise RuntimeError('NCNN no pudo recibir la imagen')

            boxes, network_s, nms_s = self.detect_boxes(
                extractor, self.boxes_blob, conf, iou, max_det
            )
            # Normalmente basta con las cajas. Para comprobar máscaras
            # también necesitamos los coeficientes de out0 y la salida out1.
            if self.validate_masks and len(boxes) and self.boxes_blob != 'out0':
                boxes, extra_network, extra_nms = self.detect_boxes(
                    extractor, 'out0', conf, iou, max_det
                )
                network_s += extra_network
                nms_s += extra_nms

            if self.validate_masks and len(boxes):
                boxes, extra_network, mask_s = self.filter_masks(extractor, boxes)
                network_s += extra_network

        # Devolver las coordenadas al tamaño del recorte de la cámara.
        stage = time.perf_counter()
        if len(boxes):
            boxes[:, :4] = ops.scale_boxes((640, 640), boxes[:, :4], source.shape)
        result = Results(source, path='', names=self.names, boxes=boxes[:, :6])
        result.speed = {'preprocess': (preprocessed - started) * 1000,
                        'inference': network_s * 1000,
                        'postprocess': (nms_s + mask_s + time.perf_counter() - stage) * 1000}
        self.last_profile = {**result.speed, 'nms_ms': nms_s * 1000,
                             'mask_ms': mask_s * 1000,
                             'total_ms': (time.perf_counter() - started) * 1000,
                             'boxes': len(boxes), 'validate_masks': self.validate_masks}
        return [result]


# ===========================================================================
# 10. Captura de vídeo y datos en pantalla
# ===========================================================================
# YOLO analiza el recorte central. Para dibujar las cajas sobre la imagen
# completa se suma el desplazamiento del recorte.

latest_detections = []
detections_lock = threading.Lock()
last_detection_time = 0.0
display_fps = 0.0


def detection_crop(frame):
    """Amplía la zona central en inferencia sin cambiar el vídeo mostrado."""
    if DETECTION_ZOOM < 1.0:
        raise ValueError('DETECTION_ZOOM debe ser al menos 1.0')
    height, width = frame.shape[:2]
    crop_width = max(1, round(width / DETECTION_ZOOM))
    crop_height = max(1, round(height / DETECTION_ZOOM))
    x0 = (width - crop_width) // 2
    y0 = (height - crop_height) // 2
    return frame[y0:y0 + crop_height, x0:x0 + crop_width], x0, y0


def update_detections(result, x_offset=0, y_offset=0):
    """Publica las cajas de la última inferencia para dibujarlas sobre vídeo en vivo."""
    global latest_detections, last_detection_time
    detections = []
    if result.boxes is not None:
        for box in result.boxes:
            confidence = float(box.conf[0].item())
            if confidence < CONF_THRES:
                continue
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            class_id = int(box.cls[0].item())
            detections.append((x1 + x_offset, y1 + y_offset,
                               x2 + x_offset, y2 + y_offset,
                               class_id, confidence))
    with detections_lock:
        latest_detections = detections
        last_detection_time = time.time()


def draw_distance_trigger_hud(frame):
    """Distancias y nivel efectivo de gatillos sobre la copia de visualización."""
    height, width = frame.shape[:2]
    scale = min(width, height) / 640.0
    font = cv2.FONT_HERSHEY_SIMPLEX

    def text(label, x, y, color=(255, 255, 255)):
        origin = (round(x), round(y))
        cv2.putText(frame, label, origin, font, 0.48 * scale,
                    (0, 0, 0), max(2, round(3 * scale)), cv2.LINE_AA)
        cv2.putText(frame, label, origin, font, 0.48 * scale,
                    color, max(1, round(scale)), cv2.LINE_AA)

    # Panel inferior: las lecturas fallidas no se muestran como distancias válidas.
    panel_top = height - round(56 * scale)
    cv2.rectangle(frame, (0, panel_top), (width - 1, height - 1), (25, 25, 25), -1)
    sensors = {sensor.name: sensor for sensor in sensor_list}
    for index, (name, label) in enumerate((('IZQ_135', 'IZQ 135'),
                                           ('FRENTE_90', 'FRENTE 90'),
                                           ('DERECHA_45', 'DER 45'))):
        sensor = sensors.get(name)
        x = width * index / 3 + 10 * scale
        text(label, x, panel_top + 20 * scale)
        distance = latest_distances[name]
        if sensor is None or distance == INVALID_DISTANCE_CM:
            value, color = 'SIN ECO', (0, 180, 255)
        else:
            value = f'{distance:.1f} cm'
            color = (0, 0, 255) if sensor.hazard else (0, 255, 0)
        text(value, x, panel_top + 43 * scale, color)

    # Barras verticales: se llenan desde abajo usando la calibración del control.
    bar_top = round(90 * scale)
    bar_bottom = panel_top - round(45 * scale)
    bar_width = max(4, round(10 * scale))
    triggers = (('LT', manual_lt, LT_REST_RAW, LT_FULL_RAW, (0, 0, 255), 28 * scale),
                ('RT', manual_rt, RT_REST_RAW, RT_FULL_RAW, (0, 255, 0), width - 40 * scale))
    for label, raw, rest, full, color, x in triggers:
        x = round(x)
        level = trigger_to_normalized(raw, rest, full)
        cv2.rectangle(frame, (x, bar_top), (x + bar_width, bar_bottom), (45, 45, 45), -1)
        if level > 0:
            fill_top = bar_bottom - round((bar_bottom - bar_top) * level)
            cv2.rectangle(frame, (x, fill_top), (x + bar_width, bar_bottom), color, -1)
        cv2.rectangle(frame, (x, bar_top), (x + bar_width, bar_bottom), color, 1)
        text(label, x - 5 * scale, bar_top - 12 * scale, color)
        text(f'{level:.0%}', x - 12 * scale, bar_bottom + 23 * scale, color)
    return frame


def draw_live_overlays(frame):
    """Añade detecciones recientes y el FPS al frame actual de la cámara."""
    with detections_lock:
        detections = list(latest_detections)
        age = time.time() - last_detection_time

    if age < 0.5:
        for x1, y1, x2, y2, class_id, confidence in detections:
            label = f"{CLASS_NAMES.get(class_id, f'class_{class_id}')} {confidence:.2f}"
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)
            cv2.putText(frame, label, (x1, max(20, y1 - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2,
                        cv2.LINE_AA)

    if DETECTION_ZOOM > 1.0:
        _, x0, y0 = detection_crop(frame)
        crop_w = round(frame.shape[1] / DETECTION_ZOOM)
        crop_h = round(frame.shape[0] / DETECTION_ZOOM)
        cv2.rectangle(frame, (x0, y0), (x0 + crop_w, y0 + crop_h),
                      (0, 255, 255), 1)

    autonomous = mode == 'autonomous'
    fps, updated = live_yolo_rate if autonomous else live_camera_rate
    if time.monotonic() - updated > 1.5:
        fps = 0.0
    label = 'FPS YOLO' if autonomous else 'FPS camara'
    cv2.putText(frame, f"{label}: {fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2,
                cv2.LINE_AA)
    return draw_distance_trigger_hud(frame)

camera_frame_count = 0
yolo_frame_count = 0
display_frame_count = 0

# Tasas recientes para el HUD, independientes de los promedios de telemetría.
live_camera_rate = (0.0, 0.0)
live_yolo_rate = (0.0, 0.0)
live_inference_profile = {}
camera_overlay_ms = 0.0
display_show_ms = 0.0
display_events_ms = 0.0


def camera_loop():
    """Captura una sola fuente RGB888 y la distribuye a YOLO y a la pantalla.

    La cola siempre conserva el fotograma más nuevo para priorizar baja latencia
    frente al procesamiento de todos los fotogramas capturados.
    """
    global stop_program, camera_frame_count, live_camera_rate, camera_overlay_ms
    rate_start = time.monotonic()
    rate_frames = 0

    next_display_at = 0.0
    picam2 = None
    started = False
    try:
        print("[CAMARA] Inicializando Picamera2...")
        picam2 = Picamera2()
        config = picam2.create_video_configuration(
            main={"size": (CAMERA_SIZE, CAMERA_SIZE), "format": "RGB888"},
            controls={"FrameRate": CAMERA_FPS}
        )
        picam2.configure(config)
        picam2.start()
        started = True
        time.sleep(1)
        print(f"[CAMARA] Cámara lista (objetivo: {CAMERA_FPS} FPS)")

        while not stop_program:
            frame = picam2.capture_array()
            camera_frame_count += 1
            now = time.monotonic()
            rate_frames += 1
            if now - rate_start >= 1.0:
                live_camera_rate = (rate_frames / (now - rate_start), now)
                rate_start, rate_frames = now, 0

            put_latest(yolo_frame_queue, (frame, now))

            if SHOW_CAMERA and (mode != 'autonomous' or now >= next_display_at):
                # En autónomo se limita la visualización a 15 FPS. La captura se mantiene a 30 FPS.
                next_display_at = now + 1 / AUTO_DISPLAY_FPS - 0.004
                overlay_start = time.perf_counter()
                # Este controlador entrega RGB888 en el orden esperado por la
                # visualización; convertirlo intercambiaría los canales rojo y azul.
                frame_bgr = draw_live_overlays(frame.copy())
                camera_overlay_ms = (time.perf_counter() - overlay_start) * 1000
                put_latest(display_queue, frame_bgr)

    except Exception:
        stop_program = True
        drive.stop_all()
        raise
    finally:
        print("[CAMARA] Deteniendo cámara...")
        if picam2 is not None:
            try:
                if started:
                    picam2.stop()
            finally:
                picam2.close()
        print("[CAMARA] Cámara detenida")


# ===========================================================================
# 11. Selección de la señal y confirmación de la maniobra
# ===========================================================================
# El UGV se detiene para confirmar la señal con imágenes nuevas.


class SignDecision:
    def __init__(self, confirm_frames=2, clear_frames=3):
        self.confirm_frames = confirm_frames
        self.clear_frames = clear_frames
        self.reset()

    def reset(self):
        self.latched = None  # Última señal aceptada.
        self.candidate = None  # Señal que se está comprobando.
        self.count = 0
        self.missing = 0
        self.clear_started = None
        self.cancel_pause()

    def record_absence(self, captured_at):
        """Para aceptar otra flecha deben cumplirse los dos mínimos de ausencia."""
        self.candidate = None
        self.count = 0
        self.missing += 1
        if self.clear_started is None:
            self.clear_started = captured_at

        elapsed = captured_at - self.clear_started
        if self.missing >= self.clear_frames and elapsed >= SIGN_REARM_CLEAR_S:
            self.latched = None

    def record_detection(self, label):
        self.missing = 0
        self.clear_started = None
        if label == self.candidate:
            self.count += 1
        else:
            self.candidate = label
            self.count = 1

    def cancel_pause(self):
        self.pending = False
        self.pause_label = None
        self.pause_started = 0.0
        self.stationary_frames = 0

    def observe(self, label, captured_at):
        """Devuelve la maniobra solo tras confirmarla con imágenes nuevas."""
        if label is None:
            self.record_absence(captured_at)
            self.cancel_pause()
            return None

        self.record_detection(label)
        # Una señal ya aceptada bloquea las siguientes hasta que desaparece.
        # Un STOP puede interrumpir una orden distinta, pero no repetir otro STOP.
        repeated = label == self.latched
        blocked = self.latched is not None and label != 'STOP'
        if repeated or blocked:
            self.cancel_pause()
            return None

        now = time.monotonic()
        if label != self.pause_label:
            self.pending = True
            self.pause_label = label
            self.pause_started = now
            self.stationary_frames = 0
        # No cuentan los fotogramas que ya estaban en la cola al parar.
        if captured_at > self.pause_started:
            self.stationary_frames += 1
        if now - self.pause_started < SIGN_PAUSE_S:
            return None
        if self.stationary_frames < self.confirm_frames or self.count < self.confirm_frames:
            return None
        return label

    def accept(self, label):
        self.latched = label
        self.cancel_pause()


def predict_signs(model, image):
    """Procesa una imagen. YOLO devuelve una lista con un único resultado."""
    results = model.predict(
        source=image,
        imgsz=IMG_SIZE,
        conf=CONF_THRES,
        iou=IOU_THRES,
        verbose=False,
        retina_masks=False,
        max_det=MAX_DET,
        device="cpu",
    )
    return results[0]


def select_sign(result, frame_shape):
    """Elige la señal válida con mayor confianza. En un empate conserva la primera."""
    if result.boxes is None:
        return None

    # El 1 % se calcula sobre la imagen completa, aunque YOLO vea un recorte.
    height, width = frame_shape[:2]
    min_area = MIN_SIGN_AREA_RATIO * height * width
    best_label = None
    best_confidence = -1.0

    for box in result.boxes:
        class_id = int(box.cls[0].item())
        confidence = float(box.conf[0].item())
        if class_id not in CLASS_NAMES or confidence < CONF_THRES:
            continue

        x1, y1, x2, y2 = box.xyxy[0].tolist()
        area = max(0.0, x2 - x1) * max(0.0, y2 - y1)
        if area >= min_area and confidence > best_confidence:
            best_label = CLASS_NAMES[class_id]
            best_confidence = confidence

    return best_label


def handle_sign(signs, label, captured_at):
    """Confirma la señal y decide si ejecutarla o guardarla tras el retroceso."""
    global auto_obstacle_sign
    action = signs.observe(label, captured_at)
    if signs.pending:
        stop_autonomous_action()

    # Si desaparece la señal de recto, se conserva la orden de avance.
    if action is None or not rb_pressed:
        return

    with mode_transition_lock:
        if auto_obstacle_waiting:
            if auto_obstacle_deadline is None or time.monotonic() > auto_obstacle_deadline:
                return
            # Mientras haya peligro, guardar solo la primera orden o un STOP.
            if auto_obstacle_sign is None or action == 'STOP':
                auto_obstacle_sign = action
                signs.accept(action)
        elif schedule_sign_action(action):
            signs.accept(action)


def record_inference(model, result, captured_at, inference_started, now):
    global live_inference_profile
    profile = getattr(model, 'last_profile', result.speed)
    live_inference_profile = {
        **profile,
        'call_ms': (now - inference_started) * 1000,
        'queue_ms': (inference_started - captured_at) * 1000,
        'frame_age_ms': (now - captured_at) * 1000,
    }


def record_control_time(captured_at, inference_started, now):
    global live_inference_profile
    control_done = time.monotonic()
    live_inference_profile = {
        **live_inference_profile,
        'control_ms': (control_done - now) * 1000,
        'cycle_ms': (control_done - inference_started) * 1000,
        'frame_age_ms': (control_done - captured_at) * 1000,
    }


def decide_manoeuvre(signs, result, frame_shape, captured_at, inference_started, now):
    """Vuelve a comprobar el estado, porque puede haber cambiado durante la detección."""
    if (mode != 'autonomous' or mode_transition_active
            or not controller_connected
            or (get_emergency() and not auto_obstacle_waiting)):
        signs.reset()
        return

    if sign_action_running or captured_at <= sign_action_finished_at:
        # No usar para decidir imágenes tomadas durante la maniobra anterior.
        signs.cancel_pause()
        return

    label = select_sign(result, frame_shape)
    handle_sign(signs, label, captured_at)
    record_control_time(captured_at, inference_started, now)


def yolo_loop():
    """Procesa el último fotograma disponible durante la conducción autónoma.

    Publica las detecciones para la pantalla y delega las maniobras en otro hilo,
    de modo que una orden prolongada no detenga la inferencia.
    """
    global stop_program, yolo_frame_count, live_yolo_rate
    rate_start = time.monotonic()
    rate_frames = 0

    signs = SignDecision(SIGN_CONFIRM_FRAMES, SIGN_CLEAR_FRAMES)
    was_obstacle_waiting = False

    try:
        print("[YOLO] Cargando modelo desde", MODEL_PATH)
        model = load_model(MODEL_PATH)
        print(f"[YOLO] Modelo listo; NCNN={NCNN_THREADS} hilos; "
              f"ruta={'directa' if V3_DIRECT_NCNN else 'Ultralytics'}; "
              f"máscaras={'sí' if V3_VALIDATE_MASKS or not V3_DIRECT_NCNN else 'no'}")

        while not stop_program:
            if mode != "autonomous" or mode_transition_active:
                live_yolo_rate = (0.0, time.monotonic())
                rate_start, rate_frames = time.monotonic(), 0
                signs.reset()
                was_obstacle_waiting = False
                time.sleep(0.05)
                continue

            try:
                frame, captured_at = yolo_frame_queue.get(timeout=0.05)
            except Empty:
                continue

            waiting_for_sign = (auto_obstacle_waiting
                                and auto_obstacle_deadline is not None)
            if waiting_for_sign and not was_obstacle_waiting:
                signs.reset()
            was_obstacle_waiting = waiting_for_sign
            if emergency_recovery_running or (get_emergency() and not waiting_for_sign):
                live_yolo_rate = (0.0, time.monotonic())
                rate_start, rate_frames = time.monotonic(), 0
                stop_autonomous_action()
                signs.reset()
                time.sleep(0.02)
                continue

            image, x_offset, y_offset = detection_crop(frame)
            inference_started = time.monotonic()
            result = predict_signs(model, image)
            yolo_frame_count += 1  # Solo inferencias completadas.
            now = time.monotonic()
            rate_frames += 1
            if now - rate_start >= 1.0:
                live_yolo_rate = (rate_frames / (now - rate_start), now)
                rate_start, rate_frames = now, 0
            record_inference(model, result, captured_at, inference_started, now)
            update_detections(result, x_offset, y_offset)
            decide_manoeuvre(signs, result, frame.shape, captured_at, inference_started, now)

    except Exception:
        stop_program = True
        drive.stop_all()
        raise
    finally:
        print("[YOLO] Hilo YOLO detenido")


# ===========================================================================
# 12. Ventana, telemetría, conexión y cierre del programa
# ===========================================================================
# OpenCV gestiona la ventana en el hilo principal.


def configure_qt_fonts():
    # OpenCV cambia la ruta de las fuentes al importarse.
    for directory in ('/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/dejavu'):
        if Path(directory).is_dir():
            os.environ['QT_QPA_FONTDIR'] = directory
            return directory
    os.environ.pop('QT_QPA_FONTDIR', None)
    return None


def create_camera_window(cv, name):
    configure_qt_fonts()
    cv.namedWindow(name, cv.WINDOW_NORMAL | cv.WINDOW_GUI_NORMAL)
    position_camera_window(cv, name)


def position_camera_window(cv, name):
    # Deja espacio para el título y el panel en el escritorio de 1494 x 611.
    cv.resizeWindow(name, 480, 480)
    cv.moveWindow(name, 20, 30)


def display_loop():
    """Muestra vídeo, atiende el teclado y calcula los FPS de pantalla.

    Debe ejecutarse en el hilo principal porque los backends gráficos de OpenCV
    no garantizan que ``imshow`` y ``waitKey`` funcionen desde un hilo daemon.
    """
    global stop_program, display_frame_count, display_fps, display_show_ms, display_events_ms

    create_camera_window(cv2, WINDOW_NAME)

    print("[DISPLAY] Ventana de vídeo activa")
    fps_window_start = time.time()
    fps_window_frames = 0
    first_frame = True

    try:
        while not stop_program:
            try:
                frame = display_queue.get(timeout=0.01)
                display_frame_count += 1
                fps_window_frames += 1
                elapsed_fps_window = time.time() - fps_window_start
                if elapsed_fps_window >= 1.0:
                    display_fps = fps_window_frames / elapsed_fps_window
                    fps_window_start = time.time()
                    fps_window_frames = 0

                display_started = time.perf_counter()
                cv2.imshow(WINDOW_NAME, frame)
                if first_frame:
                    position_camera_window(cv2, WINDOW_NAME)
                    first_frame = False
                    print('[DISPLAY] Primer fotograma mostrado; ventana en (20,30), 480x480.')
                display_show_ms = (time.perf_counter() - display_started) * 1000

            except Empty:
                pass

            events_started = time.perf_counter()
            key = cv2.waitKey(1) & 0xFF
            display_events_ms = (time.perf_counter() - events_started) * 1000
            if key in (27, ord("q")):
                print("[DISPLAY] Salida por teclado (ESC/q)")
                break
            if not first_frame and cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
                print('[DISPLAY] Ventana cerrada; deteniendo el programa.')
                break

    finally:
        stop_program = True
        try:
            if drive is not None:
                drive.stop_all()
        finally:
            cv2.destroyAllWindows()
        print("[DISPLAY] Visualización cerrada")


def print_vehicle_status():
    print(f"[MODO={mode:<10}]")
    for angle, name in ((135, 'IZQ_135'), (90, 'FRENTE_90'), (45, 'DERECHA_45')):
        distance = latest_distances[name]
        value = 'SIN ECO' if distance == INVALID_DISTANCE_CM else f'{distance:.2f} cm'
        print(f"  {angle:3}° = {value}")

    obstaculo_detectado = get_emergency()
    print(f"OBSTACULO DETECTADO: {'SI' if obstaculo_detectado else 'NO'}")
    m12, m34, source = drive.last_command
    right_display = 'libre' if m12 is None else f'{m12:+.2f}'
    left_display = 'libre' if m34 is None else f'{m34:+.2f}'
    print(f"  PWM M1/M2 (derecha)={right_display} M3/M4 (izquierda)={left_display} fuente={source}")


def print_performance(camera_fps, yolo_fps, io_pending_ms):
    profile = dict(live_inference_profile)
    profile.update(camera_fps=round(camera_fps, 2), yolo_fps=round(yolo_fps, 2),
                   display_fps=round(display_fps, 2), mode=mode,
                   overlay_ms=round(camera_overlay_ms, 2),
                   imshow_ms=round(display_show_ms, 2),
                   window_events_ms=round(display_events_ms, 2),
                   sensor_faults=sum(sensor.fault for sensor in sensor_list),
                   motor_writes=drive.motor_writes,
                   motor_io_ms=round(drive.io_last_ms, 2),
                   motor_io_pending_ms=round(io_pending_ms, 2),
                   motor_io_error=drive.io_last_error,
                   transitioning=mode_transition_active,
                   sign_action=sign_action_running,
                   obstacle_waiting=auto_obstacle_waiting)
    try:
        profile['cpu_mhz'] = int(Path('/sys/devices/system/cpu/cpufreq/policy0/scaling_cur_freq').read_text()) / 1000
        profile['cpu_c'] = int(Path('/sys/class/thermal/thermal_zone0/temp').read_text()) / 1000
    except OSError:
        pass
    print('[PERFIL] ' + json.dumps(profile))


def telemetry_loop():
    """Publica estado, rendimiento y diagnóstico de escrituras I2C bloqueadas."""
    reported_io = None
    while not stop_program:
        print_vehicle_status()

        # Tasas recientes: el tiempo en manual no reduce los FPS de YOLO.
        now = time.monotonic()
        camera_fps = live_camera_rate[0] if now - live_camera_rate[1] < 1.5 else 0.0
        yolo_fps = live_yolo_rate[0] if now - live_yolo_rate[1] < 1.5 else 0.0
        print("RENDIMIENTO")
        print(f"   Cámara:  {camera_fps:.1f} FPS ({camera_frame_count} frames)")
        print(f"   YOLO:    {yolo_fps:.1f} FPS ({yolo_frame_count} inferencias)")
        print(f"   Pantalla: {display_fps:.1f} FPS ({display_frame_count} frames)")
        pending_io = drive.io_pending
        io_pending_ms = (now - pending_io[0]) * 1000 if pending_io else 0.0
        if pending_io and io_pending_ms >= 2000 and reported_io != pending_io:
            print(f'[MOTORES] I2C bloqueado {io_pending_ms:.0f} ms; PWM={pending_io[1]}', flush=True)
            faulthandler.dump_traceback(all_threads=True)
            reported_io = pending_io
        elif pending_io is None:
            reported_io = None
        print_performance(camera_fps, yolo_fps, io_pending_ms)
        print("____________________________________________________________________________________")

        time.sleep(1)


def reset_to_manual():
    """Cancela las órdenes con mode_transition_lock adquirido."""
    global manual_steer_x, manual_rt, manual_lt, mode, rb_released_at
    global emergency_recovery_cancelled, mode_transition_active, mode_transition_generation
    drive.stop_all()
    clear_pending_emergency()  # No ejecutar un retroceso pendiente al reconectar.
    mode_transition_generation += 1
    mode_transition_active = False
    emergency_recovery_cancelled = True
    reset_obstacle_wait()
    manual_steer_x = 0
    manual_rt = RT_REST_RAW
    manual_lt = LT_REST_RAW
    rb_released_at = None
    mode = 'manual'


def on_disconnect():
    global controller_connected, rb_pressed, b_button_pressed_at
    with mode_transition_lock:
        if not controller_connected:
            return
        controller_connected = False
        reset_to_manual()
        rb_pressed = False
        with b_button_hold_lock:
            b_button_pressed_at = None
    print("[AVISO] Mando desconectado, vehículo detenido")


def on_connect():
    global controller_connected
    with mode_transition_lock:
        controller_connected = True
    print("[INFO] Mando conectado")


def controller_loop():
    """Si el mando se desconecta, detener el UGV antes de volver a buscarlo."""
    controller = XboxController(interface=os.environ.get('UGV_XBOX_DEVICE'))
    while not stop_program:
        try:
            controller.listen(timeout=60)
        except SystemExit:
            print("[AVISO] Mando desconectado o no encontrado, reintentando en 2 s...")
        except Exception as error:
            print(f"[ERROR] Error del mando Xbox: {error}")
        finally:
            on_disconnect()
        if not stop_program:
            time.sleep(2)


def start_threads():
    """Cada tarea tiene su propio bucle. La ventana se queda en el hilo principal."""
    tasks = {
        "Camara": camera_loop,
        "Ultrasonidos": ultrasonic_loop,
        "Emergencia": emergency_recovery_loop,
        "ManualDrive": manual_drive_loop,
        "YOLO": yolo_loop,
        "Telemetria": telemetry_loop,
        "Controller": controller_loop,
    }
    threads = []
    for name, task in tasks.items():
        thread = threading.Thread(target=task, name=name, daemon=True)
        thread.start()
        threads.append(thread)
        print(f"[INIT] Hilo '{name}' iniciado")
    return threads


def main():
    """Inicia las tareas, atiende la ventana y coordina la parada."""
    global stop_program
    threads = start_threads()
    try:
        if SHOW_CAMERA:
            display_loop()
        else:
            while not stop_program:
                time.sleep(0.1)

    except KeyboardInterrupt:
        print("\n[MAIN] Ctrl+C detectado")
    finally:
        # Detener el vehículo antes de esperar al cierre de los hilos.
        stop_program = True
        try:
            drive.stop_all()
        finally:
            print("[MAIN] Esperando a que terminen los hilos...")
            for thread in threads:
                thread.join(timeout=2.0)
        print("[FIN] Fin del bucle de control")


def close_hardware():
    """Intenta parar los motores incluso si el arranque quedó a medias."""
    global stop_program
    stop_program = True
    try:
        if drive is not None:
            drive.stop_all()
    finally:
        try:
            for sensor in sensor_list:
                sensor.echo_timer.close()
        finally:
            GPIO.cleanup()


if __name__ == "__main__":
    try:
        initialize_hardware()
        main()
    finally:
        close_hardware()
