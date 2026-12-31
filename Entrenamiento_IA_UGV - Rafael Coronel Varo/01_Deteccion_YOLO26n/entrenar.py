"""Lanzador reconstruido a partir de args.yaml para la primera ejecución."""
from pathlib import Path

import torch
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "05_Datasets" / "BasicDrivingDataSet__RafaCV.v1i.yolo26" / "data.yaml"


if __name__ == "__main__":
    model = YOLO(str(ROOT / "yolo26n.pt"))
    model.train(
        data=str(DATA),
        epochs=150,
        patience=20,
        imgsz=640,
        batch=8,
        workers=4,
        fliplr=0.5,
        device=0 if torch.cuda.is_available() else "cpu",
        project=str(ROOT / "nuevas_ejecuciones"),
        name="ugv_detector",
        exist_ok=False,
    )
