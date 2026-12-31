# Credits and component licences

[Overview](../README.md) · [Training inventory](training.md) · [Software](../Software_UGV%20-%20Rafael%20Coronel%20Varo)

**Rafael Coronel Varo** · [GitHub](https://github.com/rafaelcv2001) · Mechanical Engineering, Universidad de Cádiz. The project covers mechanical design, electromechanical integration, vision experiments and vehicle testing. Drawing title blocks retain the academic review credit.

## Scope of reuse

This repository accompanies a Mechanical Engineering final-year project. The [software licence](../LICENSE.md) defines the AGPL-3.0 scope for the integrated software and its source. Independent engineering documents and datasets have separate terms. Each component retains its own notices and terms. For separate permission to reuse drawings, workbooks, documentation or footage, contact the [author](https://github.com/rafaelcv2001). The project author has confirmed permission to publish the recording and its edits. This permission does not grant others a general right to reuse the footage.

## Component register

| Component | Origin and terms recorded in the delivery |
| --- | --- |
| Detection images and annotations | [BasicDrivingDataSet__RafaCV v1](https://universe.roboflow.com/kols-workspace-ogcki/basicdrivingdataset__rafacv/dataset/1), exported under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Includes project photos and [traffic-sign-detection-g03cq v3](https://universe.roboflow.com/trafficsigndetection-zqcgo/traffic-sign-detection-g03cq/dataset/3) by trafficsigndetection, also CC BY 4.0. [Attribution and processing history](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/BasicDrivingDataSet__RafaCV.v1i.yolo26/ATTRIBUTION.md). Images were resized to 640 × 640. Training augmentations varied brightness and exposure. [Source metadata](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/Procedencia_traffic-sign-detection-g03cq_v3/metadatos_fuente.yaml). |
| Segmentation photographs and labels | Project photographs. Roboflow exports [03-06 v2](https://universe.roboflow.com/kols-workspace-ogcki/03-06/dataset/2) and [03-06 v4](https://universe.roboflow.com/kols-workspace-ogcki/03-06/dataset/4) state MIT. The [v2 notice](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/03-06.v2i.yolo26/LICENSE.txt) and [v4 notice](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/03-06.v4-final.yolo26/LICENSE.txt) cover the project photographs and labels in those two exports. See also [05_Datasets](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets). |
| YOLO26n, YOLO26n-seg and exports | [Ultralytics 8.4.59 notice](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/Licencias/Ultralytics_8.4.59_AGPL-3.0.txt). The checkpoints and [NCNN metadata](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model/metadata.yaml) identify AGPL-3.0. The NCNN runtime is a separate dependency. See the [upstream source](https://github.com/ultralytics/ultralytics/tree/v8.4.59) and the [training scripts](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo). |
| Structured pruning | [Torch-Pruning 1.6.1, MIT](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/Licencias/Torch-Pruning_1.6.1_MIT.txt) |
| Motor control dependency | [Adafruit Motor 3.4.20, MIT](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Licencias/Adafruit_Motor_3.4.20_MIT.txt) |

The [setup notes](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Requisitos_UGV.txt) list additional dependencies installed on the vehicle. Their packages are not bundled. The project drawings, workbooks, recording and documentation carry no additional blanket permission for reuse here.

## Source and notices

- **Detection data.** The source and project links above identify the exported datasets. Retain the source attribution, [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/) and a record of changes with copies. See [the project export](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/BasicDrivingDataSet__RafaCV.v1i.yolo26/README.dataset.txt) and [the source record](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/Procedencia_traffic-sign-detection-g03cq_v3/README.dataset.txt).
- **Segmentation data.** [v2](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/03-06.v2i.yolo26/README.dataset.txt) and [v4](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/03-06.v4-final.yolo26/README.dataset.txt) identify [MIT](https://opensource.org/license/mit). Copyright (c) 2026 Rafael Coronel Varo. Keep the copyright and permission notices included with the two datasets when redistributing them or substantial parts of them. MIT notices for Torch-Pruning and Adafruit refer to those packages only.
- **Models and code.** The [Ultralytics terms](https://www.ultralytics.com/license), [bundled AGPL text](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/Licencias/Ultralytics_8.4.59_AGPL-3.0.txt) and the relevant source govern reuse of the YOLO components. The project includes the [training scripts](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP), [exporter](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP/exportar_ncnn.py), [pruning procedure](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/probar_poda.py), [controller](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Conducci%C3%B3n_Autonoma_UGV%20-%20Rafael%20Coronel%20Varo.py) and [experiment inventory](training.md). The detector fine-tuning archive is incomplete. Check the terms and corresponding source requirements for any distribution of the combined software and weights.

### Model provenance

The three pretrained checkpoint files identify Ultralytics 8.3.222 in their stored metadata. The six project checkpoint files and four NCNN exports identify 8.4.59. All thirteen records carry AGPL-3.0 notices. These version strings describe the stored artefacts. They do not identify the version of every dependency installed on the vehicle.

| Project step | Files and changes | Recorded dates |
| --- | --- | --- |
| Detection | [Detector training](training.md) from YOLO26n, 79-epoch run. The later fine-tuning experiment is documented separately and its weights are absent. | 1 June 2026 |
| Segmentation | Three-class and four-class training runs from YOLO26n-seg. The fourth class adds STOP and changes the class order. | 3 and 10 June 2026 |
| Deployment | Export of the four-class model to NCNN, then three independent channel-pruning and fine-tuning runs with separate exports. | 3 July and 7 November 2026 |
| Delivery | Relative paths and changes to benchmark reporting, as recorded in the [training notes](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/LEEME.txt). Historical paths within the distributed files were anonymised during repository preparation. | 30 and 31 December 2026 |

### Alcance de la entrega

La [licencia del software](../LICENSE.md) cubre el programa de control, los scripts y las configuraciones que forman parte de la aplicación. Los datos, las bibliotecas y los modelos conservan sus propios avisos. Los conjuntos 03-06 v2 y v4 incluyen su aviso MIT. El conjunto de detección conserva la atribución CC BY 4.0. El autor ha confirmado el permiso de difusión del material audiovisual, incluidas las versiones editadas. Este permiso no concede una licencia general de reutilización de las grabaciones, los planos ni las mediciones.

### Figures from the final-year project

The [illustrated guide](figures.md) credits Rafael Coronel Varo and retains the original figure numbers. Figures 22, 26, 28, 30, 34, 35, 36, 43 and 44 are individual project illustrations. Figures 56 and 57 link to the original validation outputs in the training directory. The software licence does not extend to independent academic illustrations.

### Publication notes

- The Python sources, dataset images and labels, training plots, CSV measurements, licences and NCNN `.bin` and `.param` files retain their source bytes.
- The copied spreadsheets omit local paths and shopping tracking parameters. Worksheet data, formulas, cached results and charts remain unchanged. The training YAML and JSON files use anonymised path prefixes. In the nine PyTorch archives only historical path strings and their archive checksums changed. The stored tensor files are byte-identical.
- The specification copy has a redacted cover and no document metadata or annotations. The full recording retains all frames and the original audio, with private desktop areas obscured. The animated excerpt and [social preview](media/social.png) use footage of the prototype. The [turn plot](media/turns.svg) is derived from the [workbook](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx).
- The [38-second edit](https://github.com/rafaelcv2001/Design-and-Development-of-a-Low-Cost-AI-Powered-UGV/releases/download/v1.1.0/UGV-38s.mp4) uses footage from the redacted recording and a view from drawing 1. The [design comparison](mechanics.md) uses drawings 8 and 1 and a cropped frame from the same recording.
