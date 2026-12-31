# From a right arrow to a turn

[English overview](../README.md) · [Portada en español](../README.es.md) · [Full MP4 / Descargar vídeo](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4)

The footage shows the onboard view and the vehicle from outside in **separate runs**. Times refer to the full recording. The box and class score below come from the filmed display. The explanations in the table are editorial notes based on the [controller](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py). The recording has no synchronised motor log.

![The original camera display marks the right arrow with a bounding box and the label Arrow right 0.55.](media/detection.jpg)

| Video time | What is visible | How to read it |
| --- | --- | --- |
| 00:45 | The onboard overlay reads `Arrow right 0.55`. The sign moves out of view. | The score clears the confidence threshold. One frame alone cannot prove that the size and confirmation checks passed. |
| 02:34–02:35 | The robot faces a green right arrow and pauses. | During confirmation the program stops the drive and waits for fresh frames of the same class. |
| 02:35–02:38 | The chassis turns right and comes to rest. | In `turn_timed` the left wheels drive forward, the right wheels coast and the program then commands a stop. The clip does not measure the angle. |

For a different response, watch **02:21–02:28**. The UGV approaches the STOP sign, pauses and resumes forward motion. The programmed hold is three seconds after confirmation. The start of the hold is not timestamped on screen.

## Lectura de la secuencia

El recuadro y la confianza de 00:45 proceden de la pantalla real. La toma exterior de 02:34–02:38 corresponde a otro ensayo. El programa comprueba la confianza y el área, detiene el vehículo para confirmar la flecha y ordena el giro. Las ruedas izquierdas avanzan y las derechas quedan libres. La duración programada se consulta en el código y los ángulos se obtienen del [Excel](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx).

El MP4 conserva la duración y la pista de audio. Se han ocultado zonas del escritorio por privacidad. La animación de portada recorta la toma exterior y ajusta la luminosidad. Los tiempos se han redondeado al segundo.

[Control logic](architecture.md) · [Experimental results](results.md)
