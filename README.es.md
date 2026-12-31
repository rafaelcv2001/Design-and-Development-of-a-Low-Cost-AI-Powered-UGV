<h1 align="center">UGV de bajo coste con inteligencia artificial</h1>

<p align="center">El robot interpreta flechas y señales de STOP con una Raspberry Pi 5 para avanzar, girar y detenerse.</p>

<p align="center"><a href="README.md"><strong>English</strong></a> · <a href="docs/tribunal.md">Guía del TFG</a> · <a href="docs/mechanics.md">Diseño</a> · <a href="docs/architecture.md">Control</a> · <a href="docs/results.md">Resultados</a> · <a href="Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py">Código</a></p>

<p align="center">
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.1.0/UGV-38s.mp4"><img width="100%" src="docs/media/turn.gif" alt="Vista isométrica del conjunto junto al prototipo real, que detecta una flecha y gira hacia la derecha."></a>
  <br>
  <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.1.0/UGV-38s.mp4"><strong>Descargar demo · 38 s · EN</strong></a> &nbsp;·&nbsp; <a href="https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4">Vídeo completo · 3 min 36 s · ES</a>
</p>

<div align="center">

| Hardware con IVA | Modelo NCNN | Ensayos de giro |
| :---: | :---: | :---: |
| [**569,20 €**](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) | [**9,94 MB**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) | [**20**](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) |

</div>

[**Guía para el tribunal**](docs/tribunal.md) · Localiza cada plano, las celdas de los ensayos y las líneas del programa que ejecutan la maniobra.

## Del plano al prototipo

Diseñé el [chasis de dos placas de PETG](docs/mechanics.md) con un motorreductor por rueda. En el montaje final, la electrónica ocupa la placa superior y los tres sensores ultrasónicos cubren el frente y los laterales. El [plano de conjunto](Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) muestra cómo se distribuyen en 156,85 mm de ancho.

## ¿Por qué se detiene antes de girar?

En el [minuto 03:11 de la grabación](docs/demo.md), el UGV se detiene frente a una flecha. El programa comprueba que **YOLO26n-seg** la sigue detectando en imágenes nuevas. Una vez confirmada la dirección, [acciona las dos ruedas izquierdas](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L907-L932) durante 0,75 s y deja libres las derechas. El operador supervisa la marcha con un mando Xbox.

## Qué medí y qué cambió

- **Tracción.** Medí la velocidad en vacío de las cuatro ruedas. Para compensar las diferencias en avance, tomé la más lenta como [referencia de ajuste](Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L355).
- **Visión.** Comparé [tres niveles de poda](docs/results.md#pruning-trade-off). El modelo NCNN pasó de 10,89 a **9,94 MB**. El control utiliza las cajas de detección por defecto.
- **Giro.** En [diez ensayos por sentido](docs/results.md), el ángulo medio fue **9,19° mayor a la derecha**. Si la siguiente señal queda fuera del encuadre, el operador puede corregir la orientación en modo manual.

## Documentación

[Guía visual del UGV](docs/figures.md) · [Montaje y arranque](docs/setup.md) · [Pliego](docs/Pliego_de_Condiciones.pdf) · [Presupuesto](Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) · [Entrenamiento](docs/training.md) · [Modelo NCNN](Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) · [Licencias](docs/credits.md)

Antes de alimentar los motores, consulta la [vuelta a manual](docs/architecture.md). Al soltar RB puede mantenerse la última orden durante 1,5 s.

**[Rafael Coronel Varo](https://github.com/rafaelcv2001)** · Trabajo de Fin de Grado en Ingeniería Mecánica · Universidad de Cádiz
