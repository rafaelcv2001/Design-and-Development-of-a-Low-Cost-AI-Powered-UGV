<h1 align="center">UGV de bajo coste con inteligencia artificial</h1>

<p align="center">El robot usa una Raspberry Pi 5 para interpretar las señales y decidir cuándo girar o detenerse.</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a> &nbsp;·&nbsp;
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4">Descargar MP4</a> &nbsp;·&nbsp;
  <a href="docs/architecture.md">Arquitectura</a> &nbsp;·&nbsp;
  <a href="docs/results.md">Resultados</a> &nbsp;·&nbsp;
  <a href="Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py">Código</a>
</p>

<p align="center">
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4"><img width="100%" src="docs/media/turn.gif" alt="Vista isométrica del conjunto junto al prototipo real, que detecta una flecha y gira hacia la derecha."></a>
  <br>
  <sub><a href="Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf">Planos</a> · Giro a la derecha (03:11) · <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4">Vídeo (03:36)</a></sub>
</p>

<div align="center">

| Hardware con IVA | Modelo NCNN | Ensayos de giro |
| :---: | :---: | :---: |
| [**569,20 €**](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) | [**9,94 MB**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) | [**20**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) |

</div>

## ¿Cómo gira el robot con cuatro ruedas de orientación fija?

Diseñé el [chasis](Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) con dos placas de PETG impresas en 3D. Cada rueda tiene su propio motorreductor. En el giro de la portada, las ruedas izquierdas impulsan el vehículo y las derechas quedan libres. El chasis gira mientras los neumáticos se deslizan lateralmente sobre el suelo.

La pausa antes del giro es intencionada. Cuando **YOLO26n-seg** [detecta una flecha](docs/demo.md), el vehículo se detiene para confirmar su dirección en nuevas imágenes. Si la flecha apunta a la derecha, la Raspberry Pi [acciona los motores izquierdos](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L907-L932) durante 0,75 s. Tres sensores ultrasónicos pueden interrumpir la maniobra y el operador puede retomar el control con un mando Xbox.

## ¿Qué revelaron los ensayos?

**Visión artificial.** Comparé [tres niveles de poda de canales](docs/results.md#pruning-trade-off). El modelo NCNN que utilicé en la Raspberry Pi ocupa **9,94 MB** frente a los 10,89 MB del modelo original.

**Velocidad de las ruedas.** Con la misma orden de avance, los cuatro motores giraban a distintas velocidades. Medí la velocidad en vacío de cada rueda y tomé la más lenta como [referencia para ajustar las demás](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L355).

**Ángulo de giro.** Realicé [diez ensayos por sentido](docs/results.md) con órdenes de 0,75 s. El vehículo giró de media **9,19° más a la derecha** que a la izquierda. Como el sistema no mide la orientación final, puede ser necesario corregir la trayectoria para que la cámara capte la siguiente señal.

## Explora el proyecto

- [Montaje y puesta en marcha](docs/setup.md) · [Pliego de condiciones](docs/Pliego_de_Condiciones.pdf) · [Presupuesto desglosado](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx)
- [Entrenamiento y datos](docs/training.md) · [Modelo desplegado](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model)
- [Control y vuelta a manual](docs/architecture.md) · [Licencias y créditos](docs/credits.md)

Antes de alimentar los motores, consulta las [instrucciones de uso](docs/setup.md). Al soltar RB puede mantenerse la última orden durante los 1,5 s de retorno a manual.

**[Rafael Coronel Varo](https://github.com/rafaelcv2001)** · Trabajo de Fin de Grado en Ingeniería Mecánica · Universidad de Cádiz
