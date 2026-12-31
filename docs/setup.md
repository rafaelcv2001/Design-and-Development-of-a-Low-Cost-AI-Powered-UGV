# Hardware and first run

[Overview](../README.md) · [Guía original en español](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Requisitos_UGV.txt) · [Assembly drawings](../Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) · [Specifications](Pliego_de_Condiciones.pdf) · [Budget](../Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx)

[Design comparison and prototype](mechanics.md) · [Índice de planos y mediciones](tribunal.md)

### Mechanical and electrical layout

The final chassis uses two printed PETG plates joined by spacers. The lower plate supports the four fixed-axis geared motors. The camera must see past the sensor brackets. The centre sensor faces forward and the two side sensors point 45° to either side. Look at drawing numbers 1–3 for the assembly, 4–5 for the side mounts, 6–7 for the plates and 8 for the earlier configuration. The PDF page order differs from the drawing numbers.

- The Raspberry Pi 5 (8 GB) hosts the IMX219 CSI camera, the Xbox receiver interface and the Adafruit DC & Stepper Motor Bonnet on I²C. The code maps the right rear/front pair to M1/M2 and the left rear/front pair to M3/M4.
- The prototype separates traction power (protected, switched battery branch with an XL4015 converter) from the Pi supply (X728). The traction switch does not shut down the Pi. Refer to sections 2 and 3 of the [specifications](Pliego_de_Condiciones.pdf) for the power branches, mechanical checks and echo voltage dividers. Keep traction disconnected during wiring and software setup.
- Three HC-SR04 sensors use BCM numbering. Each Echo line has a divider before the GPIO input.

| Direction | TRIG | ECHO |
| --- | ---: | ---: |
| Left, 135° | 17 | 27 |
| Front, 90° | 22 | 23 |
| Right, 45° | 24 | 25 |

### Run an existing build

Use a short checkout path. Keep [Software](../Software_UGV%20-%20Rafael%20Coronel%20Varo) and [Training](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo) at the same level. No training step is required. The recorded environment was Raspberry Pi OS 64-bit (Trixie), Python 3.13.5, a graphical session, I²C enabled and an Xbox controller recognised by joydev. Allow the user to access GPIO, I²C, the CSI camera and `/dev/input/js*`.

Follow [Requisitos_UGV.txt, section 3](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Requisitos_UGV.txt) for the system packages and virtual environment versions. Picamera2, libcamera, lgpio and RPi.GPIO come from the OS. Use a GUI build of OpenCV. Install the recorded CPU builds of PyTorch and Torchvision compatible with the Pi before installing Ultralytics. The two packages in the last command below are only part of the dependency list.

From the repository root, in a shell on the Pi, create the environment once. Install the other listed dependencies inside it.

```sh
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python3 -m pip install "adafruit-circuitpython-motor==3.4.20" "Adafruit-Blinka-Raspberry-Pi-PWM==1.0.2"
```

The [path selection](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L85-L92) checks `modelos_podados/fuerte_ncnn_model` beside the driving script **first**, even if incomplete. The distributed tree has no override. Check the [strong export](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) without importing any hardware modules.

```sh
(
  set -eu
  sw="Software_UGV - Rafael Coronel Varo"
  model="Entrenamiento_IA_UGV - Rafael Coronel Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model"
  test ! -e "$sw/modelos_podados/fuerte_ncnn_model"
  for f in metadata.yaml model.ncnn.param model.ncnn.bin
  do
    test -s "$model/$f"
  done
  test -f "$sw/Conducción_Autonoma_UGV - Rafael Coronel Varo.py"
  echo "Files present"
)
```

Proceed only after **Files present**, the hardware checks in section 3 of the specifications and a clear test area including the rear. Start with the triggers released. Run a single instance from the activated environment.

```sh
cd "Software_UGV - Rafael Coronel Varo"
python3 -u "Conducción_Autonoma_UGV - Rafael Coronel Varo.py"
```

Manual mode uses RT, LT and the left stick. Hold RB and tap X to change modes. Automatic entry can start forward movement. An obstacle can trigger reverse in either mode. Releasing RB can leave the prior command active until the 1.5 s return to manual. Exit with Esc or q in the video window, or hold B for 3 s. See [interlocks and recovery](architecture.md).

These commands were checked against the supplied paths and instructions. The file check was exercised without motors. Package installation and a fresh vehicle run remain untested.

### Puesta en marcha

Sigue [Requisitos_UGV.txt](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Requisitos_UGV.txt) para preparar la Raspberry Pi. Mantén ambas carpetas juntas. Comprueba los tres archivos del modelo y la ausencia de la ruta alternativa antes del arranque. La zona trasera debe quedar libre porque el sistema puede retroceder en ambos modos. El programa arranca en manual. RB + X cambia de modo. Soltar RB no garantiza la parada inmediata.
