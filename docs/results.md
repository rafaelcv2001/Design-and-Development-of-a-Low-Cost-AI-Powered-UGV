# Experimental results

[Overview](../README.md) · [Resumen en español](../README.es.md) · [Measurement workbook](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) · [Control logic](architecture.md)

## How close was a timed turn to 90°?

![Twenty measured turns at 0.75 seconds. Right mean 80.25 degrees with a sample standard deviation of 6.11. Left mean 71.06 degrees with a standard deviation of 11.52. All fell short of 90 degrees.](media/turns.svg)

Each dot represents one trial. Vertical separation only makes overlapping trials visible. Diamonds mark the means and whiskers show one sample standard deviation (denominator n − 1). The dashed line marks 90°. The whiskers describe dispersion, not confidence intervals.

| Direction | Trials | Mean ± sample SD | Min to max | Mean shortfall |
| --- | ---: | ---: | ---: | ---: |
| Right | 10 | 80.25° ± 6.11° | 66.58° to 89.16° | 9.75° |
| Left | 10 | 71.06° ± 11.52° | 54.90° to 84.81° | 18.94° |

[Hoja1](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx) records a 0.75 s command in B6. For each trial, take the absolute difference between the two headings in E and F. Column G contains the resulting angle. Use rows 7–16 for right and 17–26 for left. Subtract the measured angle from 90° for the shortfall. The summary in column L covers the right-hand block only. O and P summarise both directions separately. The [test procedure](Pliego_de_Condiciones.pdf) describes overhead imaging and measuring the same side of the chassis before and after each turn.

All twenty turns fell short. Left turns averaged 9.19° less rotation and varied more. The program commands the same duration in both directions and has no heading measurement to close the loop. A poorly aligned vehicle may lose sight of the next arrow. The operator can switch to manual to realign it. The data do not isolate the contributions of slip, motor variation and floor contact.

## Ultrasonic measurements

[Compare the front and side readings at 20 cm](figures.md#ultrasonidos). The plots use different vertical scales.

The [ultrasonic workbook](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Resultado%20Mediciones%20Ultrasonidos.xlsx) contains six time series at nominal distances of 10, 15 and 20 cm. On Sheet1, D/J/P contain 74 samples each at 90° (rows 7–80). BF/BN/BV start the three blocks at 45°, each with 75 time rows (7–81). The latter contain multiple readings per row. The 447 time rows are not 447 independent vehicle stops.

At a nominal 20 cm the workbook reports 19.41 cm for the front setup and 42.83 cm for the 45° setup (row 83). Do not extrapolate the frontal response to angled targets. A missed echo is possible. The [controller](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py#L67-L74) uses a shorter lateral threshold. These measurements do not establish an optimum threshold or a stopping distance.

## Pruning trade-off

Each independent run starts from the four-class [segmentation checkpoint](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP/runs/segment/ugv_seg/v1/weights). The [validation function](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/probar_poda.py) evaluates PyTorch weights on the validation split. The export size sums the graph and binary parameters in decimal MB. It excludes the metadata file.

| Variant and report | Requested channel ratio | Fine-tuning epochs | Mask mAP50–95, PyTorch | NCNN MB |
| --- | ---: | ---: | ---: | ---: |
| [Original](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP/best-seg_ncnn_model) | — | — | 0.8560 | 10.89 |
| [Light](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/ligera_20261107_135610/informe.json) | 10% | 10 | 0.8610 | 10.57 |
| [Medium](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/media_20261107_140441/informe.json) | 20% | 20 | 0.8574 | 10.25 |
| [Strong, deployed](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/informe.json) | 30% | 30 | 0.8615 | 9.94 |

[Strong NCNN](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) contains 9,937,367 bytes of graph and binary parameters. The 30% setting applies to selected channels. The parameter count fell from 3,054,420 to 2,816,162 (7.8%). The runs also differ in fine-tuning duration. The small score differences cannot be attributed to pruning alone.

All three reports end with a format error in the computer-side speed test after validation and export. The baseline NCNN directory was rejected. There is no controlled comparison of inference FPS on the Raspberry Pi. The video shows live counters, and the model size alone does not establish a speed gain. See [training provenance](training.md) for the separate detection experiment.

### Interpretación

Con una orden de 0,75 s, los veinte giros quedaron por debajo de 90°. La izquierda presentó mayor dispersión. Los resultados justifican mantener la supervisión y comprobar la orientación al final del giro. El valor de 0,8615 corresponde a la validación de máscaras en PyTorch. Los 9,94 MB se midieron sobre los archivos NCNN. La comparación de velocidad en la Raspberry Pi sigue pendiente.
