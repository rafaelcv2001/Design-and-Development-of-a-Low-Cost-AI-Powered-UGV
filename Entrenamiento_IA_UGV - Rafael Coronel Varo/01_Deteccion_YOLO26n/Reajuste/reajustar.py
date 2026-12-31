"""Adaptación del lanzador de reajuste. Requiere el conjunto v3 externo."""
import argparse
from pathlib import Path

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="data.yaml de BasicDrivingDataSet__RafaCV v3")
    args = parser.parse_args()
    if not args.data.is_file():
        parser.error("No se encuentra el YAML del reajuste.")
    weights = ROOT / "runs" / "detect" / "ugv_detector" / "weights" / "best.pt"
    model = YOLO(str(weights))
    model.train(
        data=str(args.data.resolve()),
        epochs=80,
        imgsz=640,
        batch=10,
        patience=30,
        device=0,
        workers=4,
        project=str(ROOT / "nuevas_ejecuciones"),
        name="reajuste",
        exist_ok=False,
    )
