from pathlib import Path

import torch
import yaml
from ultralytics import YOLO


def main():
    print(f"PyTorch:         {torch.__version__}")
    print(f"CUDA disponible: {torch.cuda.is_available()}")

    if torch.cuda.is_available():
        print(f"GPU:  {torch.cuda.get_device_name(0)}")
        print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
        device = 0
    else:
        print("Sin GPU. El entrenamiento irá por CPU (muy lento).")
        device = "cpu"

    root = Path(__file__).resolve().parent
    DATASET_YAML = str(root.parent / "05_Datasets" / "03-06.v4-final.yolo26" / "data.yaml")

    with open(DATASET_YAML, encoding="utf-8") as f:
        data = yaml.safe_load(f)

    print(f"\nClases ({data['nc']}): {data['names']}")
    assert data['nc'] == 4, f"Se esperaban 4 clases, se encontraron {data['nc']}"
    print("Conjunto de datos verificado\n")

    model = YOLO(str(root / "yolo26n-seg.pt"))

    results = model.train(
        data=DATASET_YAML,
        epochs=120,
        imgsz=640,
        batch=8,
        device=device,

        fliplr=0.0,
        flipud=0.0,
        hsv_h=0.3,
        hsv_s=0.5,
        hsv_v=0.4,
        degrees=5.0,
        scale=0.3,
        mosaic=1.0,
        copy_paste=0.0,

        cls=1.5,
        amp=True,
        optimizer="auto",
        lr0=0.01,
        cos_lr=True,

        patience=30,
        save_period=10,
        val=True,
        plots=True,
        workers=2,

        project=str(root / "nuevas_ejecuciones"),
        name="v1",
        exist_ok=False,
    )

    map50 = results.results_dict.get("metrics/mAP50(M)")
    if map50 is not None:
        print(f"mAP50 de máscaras: {map50:.3f}")
    print(f"Mejor modelo: {results.save_dir}/weights/best.pt")


if __name__ == '__main__':
    main()
