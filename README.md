<h1 align="center">Low-Cost AI-Powered UGV</h1>

<p align="center">This four-wheel robot uses a Raspberry Pi 5 to read printed signs and decide when to turn or stop.</p>

<p align="center">
  <a href="README.es.md"><strong>Español</strong></a> &nbsp;·&nbsp;
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4">Download MP4</a> &nbsp;·&nbsp;
  <a href="docs/architecture.md">Architecture</a> &nbsp;·&nbsp;
  <a href="docs/results.md">Results</a> &nbsp;·&nbsp;
  <a href="Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py">Code</a>
</p>

<p align="center">
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4"><img width="100%" src="docs/media/turn.gif" alt="The CAD assembly alongside the working prototype as it responds to a right arrow and turns on the test floor."></a>
  <br>
  <sub><a href="Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf">CAD drawing</a> · Right turn (03:11) · <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4">Full demo (03:36, ES)</a></sub>
</p>

<div align="center">

| Hardware incl. VAT | NCNN model | Turn trials |
| :---: | :---: | :---: |
| [**€569.20**](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) | [**9.94 MB**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) | [**20**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) |

</div>

## How does the robot steer with four fixed wheels?

I designed the [chassis](Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) around two 3D-printed PETG plates. Each wheel has its own geared motor. In the right turn above, the left wheels drive forward while the right wheels coast, letting the chassis pivot as the tyres slip sideways.

The pause before the turn is deliberate. Once **YOLO26n-seg** [detects an arrow](docs/demo.md), the robot stops to confirm its direction in fresh camera frames. For a right arrow, the Raspberry Pi then [drives the left motors](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L907-L932) for 0.75 s. Three ultrasonic sensors can interrupt the turn, and the operator can take back control with an Xbox controller.

## What did the tests reveal?

**Onboard vision.** I compared [three levels of channel pruning](docs/results.md#pruning-trade-off). The NCNN model I deployed on the Pi takes up **9.94 MB**, down from 10.89 MB for the original export.

**Wheel speed.** The four motors ran at different speeds under the same command. I measured each wheel’s free-running speed and used the slowest as the [reference for forward drive](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L355).

**Steering.** I ran [ten trials in each direction](docs/results.md) using the same 0.75 s command. The mean turn angle was **9.19° greater to the right** than to the left. With no heading feedback, the operator may need to realign the robot to bring the next sign into view.

## Explore the build

- [Hardware and start-up](docs/setup.md) · [Specifications](docs/Pliego_de_Condiciones.pdf) · [Itemised budget](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx)
- [Training and datasets](docs/training.md) · [Deployed model](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model)
- [Control and manual override](docs/architecture.md) · [Licences and credits](docs/credits.md)

Read the [operating instructions](docs/setup.md) before powering the motors. Releasing RB can leave the last command active during the 1.5 s return to manual mode.

**[Rafael Coronel Varo](https://github.com/rafaelcv2001)** · Mechanical Engineering final-year project · Universidad de Cádiz
