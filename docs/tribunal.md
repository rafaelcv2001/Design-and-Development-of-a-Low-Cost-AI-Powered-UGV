# Guía de consulta del TFG

[Portada en español](../README.es.md) · [Planos](../Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) · [Pliego](Pliego_de_Condiciones.pdf) · [Presupuesto](../Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx) · [Vídeo completo en español](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4)

[**Guía visual del UGV**](figures.md) · [Montaje](figures.md#montaje) · [Máquina de estados](figures.md#estados) · [Control manual](figures.md#mando) · [Ensayos a 20 cm](figures.md#ultrasonidos) · [Validación de YOLO](figures.md#visión)

Los números de plano corresponden al cajetín. Las páginas se cuentan desde la primera hoja del PDF. Las celdas remiten a los libros originales de ensayos. Los enlaces al programa abren directamente el bloque correspondiente.

## 1. Diseño y montaje

| Qué consultar | N.º de plano | Página del [PDF de planos](../Planos_UGV%20-%20Rafael%20Coronel%20Varo.pdf) |
| --- | :---: | :---: |
| Conjunto original y montaje final, [comparados aquí](mechanics.md) | 8 y 1 | 10 y 1 |
| Vista superior y sección inferior | 2 y 3 | 2 y 3 |
| Placa superior y tabla de taladros | 6 | 4 y 5 |
| Placa inferior y tabla de taladros | 7 | 6 y 7 |
| Soportes izquierdo y derecho de ultrasonidos | 4 y 5 | 8 y 9 |

**Coste del montaje final.** En [Mediciones y presupuesto](../Mediciones_y_Presupuesto_UGV%20-%20Rafael%20Coronel%20Varo.xlsx), la celda `Hardware!K39` suma **569,20 € con IVA**. La celda `E40` incluye también material ajeno al montaje final. La hoja de masa corresponde al primer montaje y contiene estimaciones.

## 2. De la detección al giro

Observa el giro de **03:11** en el [vídeo completo](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.0.0/UGV-demo.mp4). La pantalla de **00:45** muestra otra pasada. La [secuencia comentada](demo.md) distingue las imágenes reales de la interpretación del programa.

| Paso | Dónde comprobarlo |
| --- | --- |
| Modelo que carga la Raspberry Pi | [Selección de ruta y opciones](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L85-L103) · [Exportación NCNN fuerte](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) |
| Selección de una señal | [Confianza y superficie de la caja](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L1481-L1506) · [Confirmación con imágenes nuevas](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L1389-L1463) |
| Giro a la derecha | [Duración programada](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L50-L64) · [Orden a los motores izquierdos](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L907-L932) |
| Compensación de velocidad | [Velocidades en vacío y ganancias](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L322-L355) · [Aplicación de la orden](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L400-L432) |
| Señal de STOP, desde 02:21 | [Espera y condiciones de reanudación](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L933-L957) |
| Obstáculos y recuperación | [Umbrales](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L66-L74) · [Lecturas y filtrado](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L276-L308) · [Parada y retroceso](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L536-L563) |
| Intervención del operador | [Cambio de modo](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L720-L779) · [Retorno a manual al soltar RB](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L859-L880) |

El [diagrama de control](architecture.md) reúne los hilos de cámara, inferencia, mando y motores. Para localizar el programa y sus requisitos, abre [Software UGV](../Software_UGV%20-%20Rafael%20Coronel%20Varo) y [Requisitos de ejecución](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Requisitos_UGV.txt).

## 3. Contraste de los ensayos

| Magnitud | Datos y cálculo | Resultado |
| --- | --- | --- |
| [Giro a la derecha](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) | `Hoja1`, filas 7 a 16. Diferencia absoluta de E y F en G. Media en `O8`. | 80,25° |
| [Giro a la izquierda](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) | Mismo cálculo en las filas 17 a 26. Media en `P8`. | 71,06° |
| [Ultrasonidos](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Resultado%20Mediciones%20Ultrasonidos.xlsx) a 20 cm nominales | `Sheet1!Q83` para 90° y `Sheet1!BX83` para 45°. | 19,41 cm y 42,83 cm |
| [Poda fuerte](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/informe.json) | [Informes de las tres variantes](results.md#pruning-trade-off). | De 3 054 420 a 2 816 162 parámetros |

**Ejemplo de cálculo.** Para reproducir el resultado de `G7`, la operación `=ABS(E7-F7)` da 89,156° a partir de 92,226° y 3,070°. La desviación respecto a 90° es 0,844°. La duración de la orden figura en `B6`. La [gráfica de los 20 ensayos](media/turns.svg) representa la media y la desviación típica muestral de cada sentido.

La toma de portada permite ver el cambio de orientación. Los ángulos de la tabla proceden de una serie independiente medida con fotografías cenitales. Los ensayos de ultrasonidos caracterizan las lecturas según la orientación del sensor.

## 4. Modelos y datos

- [Detección](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/01_Deteccion_YOLO26n) · El valor 0,913 de mAP50 de cajas corresponde al reajuste del detector. Se conservan las gráficas. Faltan el conjunto BasicDriving v3, los pesos y el CSV de ese reajuste.
- [Segmentación con STOP](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP) · Punto de partida de la [poda estructurada](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada). Las cuatro clases del modelo final son izquierda, derecha, STOP y recto.
- [Informe de poda fuerte](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/informe.json) · Compara `parameters_before` y `parameters_after` para comprobar la reducción del número de parámetros.
- [Modelo utilizado](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) · Los 9,94 MB corresponden al grafo y los pesos NCNN. El mAP50–95 de máscaras de 0,8615 procede de la validación en PyTorch. El programa usa por defecto las cajas para decidir la maniobra.

[Inventario de datos](training.md) · [Resultados](results.md) · [Puesta en marcha](setup.md) · [Procedencia y licencias](credits.md)
