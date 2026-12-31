# Low-Cost AI-Powered UGV

[Español](README.es.md) · [Download demo (MP4)](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4) · [Architecture](docs/architecture.md) · [Results](docs/results.md) · [Control code](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py) · [Quick start](docs/setup.md)

A four-wheel robot reads printed signs on a Raspberry Pi 5 and drives, turns or stops under Xbox controller supervision. In [20 timed turns](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx), it averaged **80.25° right and 71.06° left** against a 90° target.

[![The vehicle approaches a right arrow, pauses, pivots on the inside wheels and stops in an indoor test.](docs/media/turn.gif)](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4)

*Preview · 02:34–02:38. [Follow the decision](docs/demo.md) or [download the full recording](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4) (03:36, Spanish audio).*

I built the prototype for my Mechanical Engineering degree at the University of Cádiz. The [printed chassis and sensor mounts](Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) carry four DC motors, a CSI camera and three ultrasonic sensors. The software compensates for wheel-speed differences in forward motion. A timed turn still leaves a heading error, so the operator may need to realign the vehicle for the next sign.

| Engineering result | Evidence |
| --- | --- |
| **€569.20** in final-build hardware, including VAT | [Budget, Hardware!K39](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) · excludes labour and unused parts |
| **9.94 MB** for the deployed NCNN graph and weights | [Strong pruning export](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) · [validation and limits](docs/results.md) |

The [YOLO26n-seg model](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) runs locally. By default, the controller uses bounding boxes. It has no route planner or heading feedback. **Releasing RB can leave the last command active for up to the 1.5 s mode timeout.** Read the [hardware and start-up guide](docs/setup.md) before powering the motors.

[Specifications (ES)](docs/Pliego_de_Condiciones.pdf) · [Training and datasets](docs/training.md) · [Licences and credits](docs/credits.md) · [Rafael Coronel Varo](https://github.com/rafaelcv2001)
