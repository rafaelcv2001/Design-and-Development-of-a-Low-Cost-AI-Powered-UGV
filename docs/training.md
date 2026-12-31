# Training, deployment and dataset inventory

[Overview](../README.md) · [Original training notes](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/LEEME.txt) · [Pruning results](results.md) · [Licences](credits.md)

### Four stages

1. [Detection](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/01_Deteccion_YOLO26n) uses BasicDrivingDataSet__RafaCV v1. The reconstructed launcher accompanies a 79-epoch run. Its [precision–recall curve](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/01_Deteccion_YOLO26n/runs/detect/ugv_detector/BoxPR_curve.png) gives box mAP50 of 0.834. The [separate detector fine-tuning curve](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/01_Deteccion_YOLO26n/Reajuste/Ilustracion_47_memoria.png) gives **0.913**. That later experiment lacks its BasicDriving v3 data, fine-tuned weights and epoch CSV. Its script expects an external `--data` argument and CUDA. The three stored PNGs are individual training outputs. This score does not describe the deployed model.
2. [Segmentation](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/02_Segmentacion_YOLO26n-seg) uses 03-06 v2 with left, right and straight. The numbered class 2 means straight here.
3. [Segmentation with STOP](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/03_Segmentacion_con_STOP) uses 03-06 v4. STOP becomes class 2 and straight moves to 3. It includes the four-class PyTorch checkpoint, training log and an unpruned NCNN export.
4. [Structured pruning](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada) starts each variant from that checkpoint. The [strong export](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) is selected by the driving program when there is no local override. Its class order is left, right, STOP and straight. Runtime control uses bounding boxes by default.

[Mask precision–recall curve and normalised confusion matrix](figures.md#visión) for the four-class model before pruning.

### What is actually present?

Counts use files under each split’s `images` and `labels` directories. A pair shares the same stem within the split. Empty means the text file has no non-whitespace content. Missing counts include both unmatched images and unmatched labels. Repeated images across versions count in each version.

| Dataset and configuration | Split | Images | Labels | Empty | Missing |
| --- | --- | ---: | ---: | ---: | ---: |
| [BasicDriving v1](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/BasicDrivingDataSet__RafaCV.v1i.yolo26/data.yaml) | train | 3,447 | 3,447 | 0 | 0 |
| | valid | 328 | 328 | 0 | 0 |
| | test | 164 | 164 | 0 | 0 |
| [03-06 v2](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/03-06.v2i.yolo26/data.yaml) | train | 404 | 404 | 0 | 0 |
| | valid | 115 | 115 | 0 | 0 |
| | test | 58 | 58 | 0 | 0 |
| [03-06 v4](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/03-06.v4-final.yolo26/data.yaml) | train | 469 | 469 | 3 | 0 |
| | valid | 101 | 101 | 1 | 0 |
| | test | 100 | 100 | 0 | 0 |
| **Total** | | **5,186** | **5,186** | **4** | **0** |

The three export notes report 3,939, 577 and 670 images respectively. Those totals match the files. Each YAML maps `val` to `valid/images`. The four empty files in v4 remain paired. Across v4, 89 files include class 2. File counts check coverage, not annotation quality or identical train/test splits between versions.

The separate [traffic-sign-detection-g03cq v3 folder](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/05_Datasets/Procedencia_traffic-sign-detection-g03cq_v3) holds provenance only. Its source note describes 784 images. There are no independent train, valid or test pairs in that folder. The source contributed to BasicDriving v1. It is distinct from the missing BasicDriving v3 detector fine-tuning dataset.

### Repeating an experiment

On the training computer, prepare a separate Python environment with compatible PyTorch and Torchvision builds. From [the training directory](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo) run `python -m pip install -r 04_Poda_estructurada/requirements.txt`. Run `python entrenar.py` inside 01, 02 or 03. Their launchers use paths relative to the script. From 03, `python exportar_ncnn.py` writes a fresh export. From 04 run `python probar_poda.py --variant fuerte`, substituting `ligera` or `media` for the other variants.

Historical paths in reports and training metadata are anonymised labels. Use the launchers and current data YAML files for new runs. The stored reports precede changes to the benchmark script. These commands were reviewed statically. No training or inference was run for this publication.

### Reproducibilidad

Los tres conjuntos de trabajo coinciden en número de imágenes con sus fichas de exportación. La versión v3 del reajuste de detección es distinta de la fuente pública v3. Faltan los datos, los pesos y el registro de ese reajuste. Las cuatro etiquetas vacías de 03-06 v4 se conservan. Para ejecutar el UGV basta con el [modelo NCNN](../Entrenamiento_IA_UGV%20-%20Rafael%20Coronel%20Varo/04_Poda_estructurada/resultados_poda/fuerte_20261107_141350/reajuste/weights/best_ncnn_model) y el [entorno de la Raspberry Pi](setup.md).
