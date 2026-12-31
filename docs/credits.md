# Credits and component licences

[Overview](../README.md) · [Training inventory](training.md) · [Software](../Software_UGV%20-%20Rafael%20Coronel%20Varo)

**Rafael Coronel Varo** · [GitHub](https://github.com/rafaelcv2001) · Mechanical Engineering, Universidad de Cádiz. The project covers mechanical design, electromechanical integration, vision experiments and vehicle testing. Drawing title blocks retain the academic review credit.

No repository-wide licence has been added. The following notices apply to their respective components.

| Component | Origin and terms recorded in the delivery |
| --- | --- |
| Detection images and annotations | [BasicDrivingDataSet__RafaCV v1](https://universe.roboflow.com/kols-workspace-ogcki/basicdrivingdataset__rafacv/dataset/1), exported under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Includes project photos and [traffic-sign-detection-g03cq v3](https://universe.roboflow.com/trafficsigndetection-zqcgo/traffic-sign-detection-g03cq/dataset/3) by trafficsigndetection, also CC BY 4.0. Images were resized to 640 × 640. Training augmentations varied brightness and exposure. [Source metadata](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/Procedencia_traffic-sign-detection-g03cq_v3/metadatos_fuente.yaml). |
| Segmentation photographs and labels | Project photographs. Roboflow exports [03-06 v2](https://universe.roboflow.com/kols-workspace-ogcki/03-06/dataset/2) and [03-06 v4](https://universe.roboflow.com/kols-workspace-ogcki/03-06/dataset/4) state MIT. Export notes and YAML files are preserved under [05_Datasets](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets). |
| YOLO26n, YOLO26n-seg and exports | [Ultralytics 8.4.59 notice](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/Licencias/Ultralytics_8.4.59_AGPL-3.0.txt). The checkpoints and [NCNN metadata](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model/metadata.yaml) identify AGPL-3.0. The NCNN runtime is a separate dependency. See the [upstream source](https://github.com/ultralytics/ultralytics/tree/v8.4.59) and the [training scripts](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo). |
| Structured pruning | [Torch-Pruning 1.6.1, MIT](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/Licencias/Torch-Pruning_1.6.1_MIT.txt) |
| Motor control dependency | [Adafruit Motor 3.4.20, MIT](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Licencias/Adafruit_Motor_3.4.20_MIT.txt) |

The [setup notes](../Software_UGV%20-%20Rafael%20Coronel%20Varo/Requisitos_UGV.txt) list additional dependencies installed on the vehicle. Their packages are not bundled. The project drawings, workbooks, recording and documentation carry no additional blanket permission for reuse here.

### Publication notes

- The Python sources, dataset images and labels, training plots, CSV measurements, licences and NCNN `.bin` and `.param` files retain their source bytes.
- The copied spreadsheets omit local paths and shopping tracking parameters. Worksheet data, formulas, cached results and charts remain unchanged. The training YAML and JSON files use anonymised path prefixes. In the nine PyTorch archives only historical path strings and their archive checksums changed. The stored tensor files are byte-identical.
- The specification copy has a redacted cover and no document metadata or annotations. The published recording retains all frames and the original audio, with private desktop areas obscured. The animated excerpt and [social preview](media/social.png) use footage of the prototype. The [turn plot](media/turns.svg) is derived from the [workbook](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/06_Resultados_experimentales/Mediciones%20GIRO.xlsx).
