<h1 align="center">Low-Cost AI-Powered UGV</h1>

<p align="center">A Raspberry Pi 5 reads printed arrows and STOP signs to guide this four-wheel robot.</p>

<p align="center"><a href="README.es.md"><strong>Español</strong></a> · <a href="docs/tribunal.md">Guía del TFG</a> · <a href="docs/mechanics.md">Design</a> · <a href="docs/architecture.md">Control</a> · <a href="docs/results.md">Results</a> · <a href="Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py">Code</a></p>

<p align="center">
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.1.0/UGV-38s.mp4"><img width="100%" src="docs/media/turn.gif" alt="The CAD assembly alongside the working prototype as it responds to a right arrow and turns on the test floor."></a>
  <br>
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.1.0/UGV-38s.mp4"><strong>Download highlights · 38 s · EN</strong></a> &nbsp;·&nbsp; <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4">Full recording · 3 min 36 s · ES</a>
</p>

<div align="center">

| Hardware incl. VAT | NCNN model | Turn trials |
| :---: | :---: | :---: |
| [**€569.20**](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) | [**9.94 MB**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) | [**20**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) |

</div>

## From drawing to prototype

I designed a [two-deck PETG chassis](docs/mechanics.md) with a geared motor at each wheel. The final build carries the control electronics on the upper deck and three ultrasonic sensors facing forwards and to either side. The [assembly drawing](Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) shows how they fit within a width of 156.85 mm.

## Why does the robot pause before turning?

At [03:11 in the recording](docs/demo.md), the robot pauses in front of a right arrow. The controller checks that **YOLO26n-seg** still detects it in fresh frames. It then [drives the left wheels](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L907-L932) for 0.75 s while the right wheels coast. An operator supervises the run with an Xbox controller.

## What the tests revealed

- **Drive.** I measured the free-running speed of each wheel and used the slowest as the [reference for forward drive](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L355) to compensate for differences between the four motors.
- **Vision.** I compared [three levels of channel pruning](docs/results.md#pruning-trade-off). The NCNN export shrank from 10.89 to **9.94 MB**. The controller uses bounding boxes by default.
- **Steering.** Across [ten trials in each direction](docs/results.md), the mean turn angle was **9.19° greater to the right**. If the next sign falls outside the camera view, the operator can realign the robot manually.

## Project files

[Illustrated guide (ES)](docs/figures.md) · [Hardware and setup](docs/setup.md) · [Specifications](docs/Pliego_de_Condiciones.pdf) · [Budget](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) · [Training](docs/training.md) · [NCNN model](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) · [Licences](docs/credits.md)

Read the [manual override instructions](docs/architecture.md) before powering the motors. Releasing RB can leave the last command active for up to 1.5 s.

**[Rafael Coronel Varo](https://github.com/rafaelcv2001)** · Mechanical Engineering final-year project · Universidad de Cádiz
