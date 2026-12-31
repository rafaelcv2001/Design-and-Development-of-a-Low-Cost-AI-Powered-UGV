# El UGV en 11 ilustraciones

[Guía del tribunal](tribunal.md) · [Diseño](#montaje) · [Estados](#estados) · [Mando](#mando) · [Ultrasonidos](#ultrasonidos) · [Visión](#visión)

Las referencias corresponden a las ilustraciones y a la paginación impresa del TFG de Rafael Coronel Varo. Pulsa sobre una figura para ampliarla.

## Montaje

**Ilustraciones 30 y 34 · pp. 59 y 63.** En el modelo CAD y en el prototipo se distinguen los dos niveles del chasis. La cámara y el sensor frontal permiten localizar el morro del vehículo en ambas vistas.

| Diseño final | Prototipo montado |
| :---: | :---: |
| ![Vista isométrica del diseño CAD con las dos placas y la electrónica.](media/fig-30-cad-final.png) | ![Vista frontal oblicua del vehículo montado con la cámara y los tres sensores ultrasónicos.](media/fig-34-built-ugv.jpg) |

**Ilustraciones 26 y 28 · pp. 56 y 58.** La posición de los taladros permite distinguir las placas. Las dos ranuras alargadas identifican la superior. Los [planos 6 y 7](tribunal.md#1-diseño-y-montaje) recogen las cotas y las coordenadas de los taladros.

| Placa inferior · plano 7 | Placa superior · plano 6 |
| :---: | :---: |
| ![Placa inferior con huecos para las ruedas y ranuras cortas.](media/fig-26-lower-deck.png) | ![Placa superior con dos ranuras largas y taladros para la electrónica.](media/fig-28-upper-deck.png) |

<details>
<summary>Ilustración 22 · p. 53 · Detalle del soporte de ultrasonidos</summary>

<p align="center"><img width="420" src="media/fig-22-sensor-bracket.png" alt="Vista isométrica del soporte con las dos guías laterales del sensor y los taladros de la base."></p>

Los rebajes laterales alojan la placa del sensor. Para fabricar los soportes izquierdo y derecho hay que consultar por separado los planos 4 y 5.

</details>

## Estados

**Ilustración 36 · p. 67.** Sigue las flechas desde el aviso de proximidad. Después del retroceso, el modo en el que circulaba el UGV determina si vuelve a manual o espera una señal durante un máximo de siete segundos.

![Máquina de estados con cambio de modo, parada, retroceso y espera de señal.](media/fig-36-state-machine.jpg)

El diagrama representa la secuencia prevista. La [rutina de recuperación](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L513-L563) comprueba si puede continuar. Al soltar RB, el [retorno a manual](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L859-L880) se activa tras 1,5 s. La última orden puede mantenerse durante ese intervalo.

## Mando

**Ilustración 35 · p. 66.** Los gatillos determinan el avance o retroceso y el eje horizontal del joystick reparte la orden entre ambos lados. Con los gatillos en reposo, mover el joystick por sí solo no hace girar el vehículo.

**Cómo leer las ganancias.** La figura resume la mezcla con un factor de 1,4. Para reproducir la versión entregada, el [programa](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L837-L856) multiplica el avance por 0,8 y aplica dos factores de 1,4 al término de giro antes de limitar las consignas. Con avance normalizado de 0,5 y dirección de 0,25, la base es 0,4 y el término de giro es 0,245. Resultan 0,155 a la derecha y 0,645 a la izquierda antes de la [compensación por motor](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L355).

![Diagrama del control manual desde el mando Xbox hasta los cuatro motores, con zonas muertas y compensación de velocidad.](media/fig-35-manual-control.jpg)

## Ultrasonidos

**Ilustraciones 43 y 44 · p. 73.** En ambos ensayos la distancia nominal es de 20 cm. Las escalas verticales cambian. Para comparar las lecturas hay que leer los valores en centímetros y tomar como referencia la línea azul.

**Sensor central a 90° · media de 19,41 cm**

![Lecturas frontales próximas a 19,5 cm a lo largo del ensayo.](media/fig-43-sonar-front.png)

**Sensor lateral a 45° · media de 42,83 cm**

![Tres series laterales con lecturas agrupadas alrededor de 37, 45 y 47 cm para la misma referencia de 20 cm.](media/fig-44-sonar-side.png)

En el [libro de ultrasonidos](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Resultado%20Mediciones%20Ultrasonidos.xlsx), las celdas `Sheet1!Q83` y `Sheet1!BX83` resumen las dos configuraciones. A 45° las lecturas superan la referencia en las tres series. Este ensayo caracteriza la medición de distancia. No determina la distancia de frenado del vehículo.

## Visión

**Ilustraciones 56 y 57 · pp. 87 y 88.** Corresponden al modelo de segmentación de cuatro clases tras incorporar STOP, antes de la poda. La [comparación de variantes](results.md#pruning-trade-off) evalúa una etapa posterior.

**Precisión y exhaustividad.** La curva de máscaras muestra un mAP50 de 0,976 para las cuatro clases. La leyenda permite consultar el resultado de cada señal.

![Curvas de precisión y exhaustividad por clase para las máscaras del modelo de cuatro clases.](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP/runs/segment/ugv_seg/v1/MaskPR_curve.png)

**Matriz de confusión normalizada.** Las columnas representan la clase real y las filas la predicción. En la columna de la flecha derecha, 0,95 corresponde a detecciones correctas y 0,05 a casos asignados al fondo. Es una medición de validación de imágenes, independiente de los ensayos de giro del UGV.

![Matriz de confusión con las cuatro señales y la categoría de fondo.](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP/runs/segment/ugv_seg/v1/confusion_matrix_normalized.png)

[Entrenamiento y conjuntos de datos](training.md) · [Arquitectura de control](architecture.md) · [Volver a la portada](../README.es.md)
