# How the UGV decides

[Overview](../README.md) · [Español](../README.es.md) · [Driving program](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py) · [Filmed example](demo.md)

`main` keeps the display window on the main thread. Separate threads handle the camera, inference, controller, manual drive, distance sensing, recovery and telemetry. A sign action runs in a separate thread. The display is outside the drive path.

```mermaid
flowchart TD
    C["CSI camera · IMX219"] --> Q
    subgraph PI["Raspberry Pi 5"]
        Q["Latest frame · queue of 1"] --> Y["YOLO26n-seg · NCNN"]
        Y --> D["Select box and confirm sign"]
        D --> A["Turn, stop or advance"]
        X["Mode and manual mix"] --> G["Drive interlocks"]
        X --> A
        S["Proximity and recovery"] --> G
        S --> A
        A --> G
        G --> P["Per-wheel gains and polarity"]
    end
    J["Xbox · RB + X"] --> X
    U["3 × HC-SR04"] --> S
    P --> B["I²C · Motor Bonnet · PCA9685"]
    B --> M["Right M1 M2 · Left M3 M4"]
```

[State transitions and obstacle recovery](figures.md#estados) · [Manual drive and motor gains](figures.md#mando)

### One right turn, step by step

1. [Mode selection](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L704-L779). The robot boots in manual. Hold RB and tap X. The change stops the wheels and waits one second. If RB remains held and the controller is connected, automatic mode starts with forward demand 0.5. It can move before seeing any sign.
2. [Perception](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L1570-L1633). `put_latest` drops stale frames. The camera delivers 640 × 640 frames. Inference uses a central crop at 1.5× zoom. The default [direct NCNN backend](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L999-L1006) uses three threads and leaves mask validation off. Camera FPS, completed inferences and display refresh are separate counters.
3. [Selection](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L1481-L1528). The highest-confidence recognised box must score at least 0.50 and cover at least 1% of the full frame. Equal scores keep the first box. [SignDecision](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L1389-L1463) requests a stop while pending and needs at least 0.5 s and two new frames of the same candidate. A lost candidate cancels the pause. Re-arming a turn requires at least three clear frames over at least one second. A different STOP can override a latched arrow.
4. [Actuation](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L907-L973). A right arrow calls `turn_timed(-1)`. The nominal left demand is 1.0 for 0.75 s. The right pair gets `None` (coast). For a left turn the sides swap. The turn ends with a stop. Straight requests 0.5 on both sides. STOP holds for 3 s and rechecks the mode, RB, controller and hazards before advancing.
5. [Motor output](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L432). The four fixed wheels steer by differential drive. Forward commands are scaled by the slowest measured free-running speed divided by each motor’s speed, then corrected for wiring polarity. This feed-forward correction cannot measure heading or compensate for changing skid during a turn.

### What can interrupt motion?

- [Interlocks](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L974-L997) block a new manoeuvre during another action, a mode change, controller loss, recovery or a proximity alert. The running action also checks for interruption. RB gates new automatic commands. Releasing it alone does **not** instantly cancel a running command. After [1.5 s continuously released](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L859-L880), the manual drive loop requests a stop and resets to manual. RB + X also switches back. Disconnecting the controller resets the drive.
- [Ultrasound](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L276-L308) triggers on a valid raw reading ≤20 cm ahead or ≤10 cm on either flank. Clearing requires a reading above the trigger and a rolling median above 22 or 12 cm respectively. Invalid readings clear the sensor state. `SIN ECO` provides no assurance of clearance.
- [Recovery](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L492-L577) takes priority when an alert occurs during a forward command in either mode. It stops for 0.8 s, reverses at −0.5 for 1 s if still allowed and stops again. The rear is unobserved. In automatic mode it waits up to 7 s for a sign. A timely command can stay queued until the alert clears. With no sign it returns to manual.

### Alcance de la autonomía

El operador habilita la marcha con RB + X y supervisa la trayectoria. El programa responde a cuatro señales y a avisos de proximidad. La cámara no mide el rumbo y los ultrasonidos no cubren la parte trasera. Si el giro deja fuera de campo la siguiente señal, el operador puede volver a manual y corregir la orientación. Soltar RB puede mantener la última orden durante el intervalo de retorno a manual.

[Hardware and start-up](setup.md) · [Turn measurements](results.md)
