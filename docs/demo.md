# From a right arrow to a turn

[English overview](../README.md) · [Portada en español](../README.es.md) · [Full MP4 / Descargar vídeo](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4)

[Download the 38-second edit](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.1.0/UGV-38s.mp4) · English captions, silent · 1280 × 720, 60 fps

| Short edit | Full recording | Scene |
| --- | --- | --- |
| 00:00 | 01:51.7 | Prototype detail, held frame |
| 00:04 | 00:07.7 and 00:11.6 | Xbox controls and manual drive |
| 00:10 | 00:40.7 | Detection on the filmed camera display |
| 00:15 | 03:10.0 | Right turn, external view |
| 00:19 | 02:20.6 | STOP and restart |
| 00:26 | 01:47.3 | Vehicle near a table leg, with a description of the proximity logic |
| 00:32 | [Separate measurements](results.md) | Mean turn angles over 20 trials |

The edit uses crops, brightness adjustments and English captions. The captions describe the controller. No sensor log identifies the cause of the movement near the table. The final figures come from separate experiments.

## Reading the full recording

The cover pairs the isometric assembly from [drawing 1](../Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) with the right turn at **03:11**. The animation holds its final frame so you can compare the two headings.

The footage shows the onboard view and the vehicle from outside in **separate runs**. Times refer to the full recording. The camera overlay is original. The table interprets the footage using the [controller](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py). Motor commands were not logged alongside the video.

![The original camera display marks the right arrow with a bounding box and the label Arrow right 0.55.](media/detection.jpg)

| Video time | What is visible | How to read it |
| --- | --- | --- |
| 00:45 | The onboard overlay reads `Arrow right 0.55`. The sign moves out of view. | The score clears the confidence threshold. One frame alone cannot prove that the size and confirmation checks passed. |
| 03:10.8–03:11.5 | The robot faces a green right arrow and pauses. | During confirmation the program stops the drive and waits for fresh frames of the same class. |
| 03:11.5–03:12.4 | The front of the vehicle swings to the right, ending almost side-on to the camera. | In `turn_timed` the left wheels drive forward, the right wheels coast and the program then commands a stop. See the [measured turn angles](results.md) for the separate test series. |

For a different response, watch **02:21–02:28**. The UGV approaches the STOP sign, pauses and resumes forward motion. The programmed hold is three seconds after confirmation. The start of the hold is not timestamped on screen.

## Lectura de la secuencia

El recuadro y la confianza de 00:45 proceden de la pantalla real. La toma exterior de 03:10,8–03:12,4 corresponde a otro ensayo. El programa comprueba la confianza y el área, detiene el vehículo para confirmar la flecha y ordena el giro. Las ruedas izquierdas avanzan y las derechas quedan libres. La duración programada se consulta en el código y los ángulos se obtienen del [Excel](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx).

La [versión breve](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.1.0/UGV-38s.mp4) dura 38 s y presenta rótulos en inglés sin audio. El [vídeo completo](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4) conserva la duración y la pista de audio. Se han ocultado zonas del escritorio por privacidad. La portada combina la vista isométrica del [plano 1](../Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) con un recorte de la grabación. Se ha ajustado la luminosidad y se mantiene el último fotograma para apreciar la orientación final. Los tiempos son aproximados.

[Control logic](architecture.md) · [Experimental results](results.md)
