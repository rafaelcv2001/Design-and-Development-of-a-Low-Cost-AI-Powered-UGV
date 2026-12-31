"""Exporta una copia del modelo sin sobrescribir la exportación de los ensayos."""
from pathlib import Path
from shutil import copyfile
from tempfile import mkdtemp

from ultralytics import YOLO

ROOT = Path(__file__).resolve().parent
WEIGHTS = ROOT / "runs" / "segment" / "ugv_seg" / "v1" / "weights" / "best-seg.pt"

if __name__ == "__main__":
    output = Path(mkdtemp(prefix="exportacion_", dir=ROOT))
    model = YOLO(copyfile(WEIGHTS, output / WEIGHTS.name))
    print(model.export(format="ncnn", imgsz=640, batch=1))
