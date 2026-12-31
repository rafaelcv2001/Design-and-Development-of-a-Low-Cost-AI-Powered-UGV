# Low-Cost AI-Powered UGV

[English](README.md) · [Descargar vídeo (MP4)](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4) · [Arquitectura](docs/architecture.md) · [Resultados](docs/results.md) · [Código de control](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py) · [Puesta en marcha](docs/setup.md)

Este vehículo de cuatro ruedas interpreta señales impresas en una Raspberry Pi 5 y avanza, gira o se detiene bajo la supervisión del operador. En [20 ensayos de giro](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) alcanzó una media de **80,25° a la derecha y 71,06° a la izquierda** frente a los 90° de referencia.

[![El UGV se acerca a la flecha de la derecha, se detiene, gira y vuelve a parar en un ensayo en interior.](docs/media/turn.gif)](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4)

*Vista previa · 02:34–02:38. [Cómo se decide el giro](docs/demo.md) · [Descargar vídeo completo](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4) (03:36, audio en español).*

Desarrollé el prototipo como TFG de Ingeniería Mecánica en la Universidad de Cádiz. Integré cuatro motores de corriente continua, una cámara CSI y tres sensores ultrasónicos en un [chasis con soportes impresos en 3D](Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf). El control compensa las diferencias de velocidad de las ruedas en avance. Al girar por tiempo queda un error angular que puede obligar al operador a reorientar el vehículo para encarar la siguiente señal.

| Resultado | Fuente |
| --- | --- |
| **569,20 €** de hardware del montaje final, IVA incluido | [Presupuesto, Hardware!K39](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) · excluye horas y piezas descartadas |
| **9,94 MB** del grafo y los pesos NCNN instalados | [Modelo con poda fuerte](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) · [validación y límites](docs/results.md) |

La Raspberry Pi ejecuta [YOLO26n-seg](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) y utiliza por defecto los cuadros delimitadores. El vehículo carece de planificación de rutas y de realimentación angular. **Al soltar RB puede mantenerse la última orden hasta que transcurran 1,5 s.** Consulta la [guía de montaje y arranque](docs/setup.md) antes de alimentar la tracción.

[Pliego de condiciones](docs/Pliego_de_Condiciones.pdf) · [Entrenamiento y datos](docs/training.md) · [Licencias y créditos](docs/credits.md) · [Rafael Coronel Varo](https://github.com/rafaelcv2001)
