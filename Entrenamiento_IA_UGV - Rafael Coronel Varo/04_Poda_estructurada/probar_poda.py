"""Prueba local de poda estructurada de best-seg.pt (YOLO26n-seg).

Ejemplos:
    python probar_poda.py --variant ligera
    python probar_poda.py --variant media
    python probar_poda.py --variant fuerte

Cada ejecución crea su propia carpeta en resultados_poda/. No sustituye el modelo original.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.environ["YOLO_CONFIG_DIR"] = str(ROOT / ".config_poda")
os.environ["TORCH_HOME"] = str(ROOT / ".cache_poda" / "torch")
os.environ["MPLCONFIGDIR"] = str(ROOT / ".cache_poda" / "matplotlib")
os.environ["TEMP"] = str(ROOT / ".tmp")
os.environ["TMP"] = str(ROOT / ".tmp")
(ROOT / ".tmp").mkdir(exist_ok=True)
(ROOT / ".config_poda").mkdir(exist_ok=True)
(ROOT / ".cache_poda" / "torch").mkdir(parents=True, exist_ok=True)
(ROOT / ".cache_poda" / "matplotlib").mkdir(parents=True, exist_ok=True)

import cv2
import torch
import torch_pruning as tp
from ultralytics import YOLO
from ultralytics.models.yolo.segment.train import SegmentationTrainer


# Fracción de canales de salida de seis convoluciones externas de la red.
# Son variantes independientes: siempre se parte de best-seg.pt.
VARIANTS = {
    "ligera": {"ratio": 0.10, "epochs": 10},
    "media": {"ratio": 0.20, "epochs": 20},
    "fuerte": {"ratio": 0.30, "epochs": 30},
}
TARGET_LAYERS = (1, 3, 5, 7, 17, 20)
SEGMENTATION = ROOT.parent / "03_Segmentacion_con_STOP"
MODEL_FILE = SEGMENTATION / "runs" / "segment" / "ugv_seg" / "v1" / "weights" / "best-seg.pt"
DATASET = ROOT.parent / "05_Datasets" / "03-06.v4-final.yolo26"
DATA_FILE = DATASET / "data.yaml"
ORIGINAL_NCNN = SEGMENTATION / "best-seg_ncnn_model"
OUTPUTS = ROOT / "resultados_poda"


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", required=True, choices=VARIANTS,
                        help="Intensidad: ligera, media o fuerte.")
    parser.add_argument("--epochs", type=int, default=None,
                        help="Épocas de reajuste; predeterminadas: 10, 20 o 30.")
    parser.add_argument("--batch", type=int, default=4,
                        help="Imágenes por lote. Si falta memoria GPU, prueba 2.")
    parser.add_argument("--device", default="auto",
                        help="auto, cpu o índice de GPU (por ejemplo 0).")
    parser.add_argument("--workers", type=int, default=0,
                        help="Procesos para cargar imágenes; 0 suele ser más estable en Windows.")
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--benchmark-images", type=int, default=30)
    return parser.parse_args()


def check_inputs() -> None:
    for path in (MODEL_FILE, DATA_FILE, ORIGINAL_NCNN / "model.ncnn.bin",
                 ORIGINAL_NCNN / "model.ncnn.param"):
        if not path.is_file():
            raise FileNotFoundError(path)
    for split in ("train", "valid", "test"):
        if not list((DATASET / split / "images").glob("*.jpg")):
            raise FileNotFoundError(f"Faltan imágenes: {DATASET}/{split}/images")


def count_parameters(model: torch.nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def prune_model(model: torch.nn.Module, ratio: float, imgsz: int) -> list[dict]:
    """Retira canales físicos y sus conexiones dependientes, capa por capa."""
    model = model.cpu().eval().float().requires_grad_(True)
    history = []
    for layer_index in TARGET_LAYERS:
        conv = model.model[layer_index].conv
        before = conv.out_channels
        remove_count = max(1, round(before * ratio))
        if remove_count >= before:
            raise ValueError(f"La poda dejaría vacía la capa {layer_index}")

        # Importancia L1: se retiran los filtros de menor magnitud.
        scores = conv.weight.detach().abs().sum(dim=(1, 2, 3))
        indices = scores.argsort()[:remove_count].tolist()

        # Reconstruir el grafo tras cada cambio evita índices obsoletos.
        graph = tp.DependencyGraph().build_dependency(
            model, example_inputs=torch.zeros(1, 3, imgsz, imgsz)
        )
        group = graph.get_pruning_group(conv, tp.prune_conv_out_channels, idxs=indices)
        if not graph.check_pruning_group(group):
            raise RuntimeError(f"Dependencias incompatibles en la capa {layer_index}")
        group.prune()
        history.append({"layer": layer_index, "channels_before": before,
                        "channels_after": conv.out_channels})
        # Detecta pronto un cambio que rompa la arquitectura.
        with torch.inference_mode():
            model(torch.zeros(1, 3, imgsz, imgsz))
    return history


def validate(path: Path, device: str, imgsz: int, directory: Path) -> dict:
    metrics = YOLO(str(path)).val(
        data=str(DATA_FILE), split="val", imgsz=imgsz, device=device,
        batch=4, workers=0, plots=False, project=str(directory),
        name="validacion", exist_ok=True, verbose=False,
    )
    return {"mask_map50": float(metrics.seg.map50),
            "mask_map50_95": float(metrics.seg.map),
            "box_map50": float(metrics.box.map50)}


def benchmark_ncnn(model_path: Path, images: list[Path], imgsz: int) -> dict:
    """Tiempo de predicción completa en este PC; no equivale a FPS de la Pi."""
    model = YOLO(str(model_path), task="segment")
    frames = []
    for path in images:
        frame = cv2.imread(str(path))
        if frame is not None:
            frames.append(frame)
    if not frames:
        raise RuntimeError("No se pudieron abrir las imágenes de validación")
    for i in range(5):
        model.predict(frames[i % len(frames)], imgsz=imgsz, device="cpu",
                      conf=0.4, iou=0.45, max_det=4, verbose=False)
    elapsed = []
    for frame in frames:
        start = time.perf_counter()
        model.predict(frame, imgsz=imgsz, device="cpu", conf=0.4,
                      iou=0.45, max_det=4, verbose=False)
        elapsed.append((time.perf_counter() - start) * 1000)
    median = statistics.median(elapsed)
    return {"median_ms": round(median, 2), "fps_equivalent": round(1000 / median, 2),
            "images": len(elapsed), "device": "PC CPU", "imgsz": imgsz}


def main() -> None:
    args = arguments()
    if args.epochs is not None and args.epochs < 1:
        raise ValueError("--epochs debe ser mayor que cero")
    if args.batch < 1:
        raise ValueError("--batch debe ser mayor que cero")
    if args.imgsz != 640:
        raise ValueError("El NCNN original usa entrada fija de 640 píxeles; mantén --imgsz 640")
    if args.benchmark_images < 1:
        raise ValueError("--benchmark-images debe ser mayor que cero")
    check_inputs()
    device = ("0" if torch.cuda.is_available() else "cpu") if args.device == "auto" else args.device
    variant = VARIANTS[args.variant]
    epochs = args.epochs or variant["epochs"]
    run = OUTPUTS / f"{args.variant}_{datetime.now():%Y%m%d_%H%M%S}"
    run.mkdir(parents=True)
    torch.set_num_threads(4)
    report = {"variant": args.variant, "ratio": variant["ratio"],
              "epochs": epochs, "batch": args.batch, "device": device,
              "status": "iniciada"}
    report_path = run / "informe.json"

    def save_report() -> None:
        report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    save_report()
    try:
        print("Validando el modelo original...")
        report["original_val"] = validate(MODEL_FILE, device, args.imgsz, run / "original")
        original = YOLO(str(MODEL_FILE))
        model = original.model
        report["parameters_before"] = count_parameters(model)

        print(f"Podando la variante {args.variant}...")
        report["layers"] = prune_model(model, variant["ratio"], args.imgsz)
        report["parameters_after"] = count_parameters(model)
        if report["parameters_after"] >= report["parameters_before"]:
            raise RuntimeError("No disminuyó el número de parámetros")
        report["parameter_reduction_pct"] = round(
            100 * (1 - report["parameters_after"] / report["parameters_before"]), 2)
        save_report()

        # El entrenador recibe directamente la arquitectura podada. Crear un
        # YOLO nuevo desde el YAML reconstruiría la arquitectura original.
        print(f"Reajustando durante {epochs} épocas...")
        trainer = SegmentationTrainer(overrides={
            "model": str(MODEL_FILE), "data": str(DATA_FILE), "epochs": epochs,
            "imgsz": args.imgsz, "batch": args.batch, "device": device,
            "workers": args.workers, "project": str(run), "name": "reajuste",
            "exist_ok": True, "patience": epochs, "val": True, "plots": False,
            "save": True, "amp": device != "cpu", "optimizer": "AdamW",
            "lr0": 0.001, "fliplr": 0.0, "flipud": 0.0,
        })
        trainer.model = model
        trainer.train()
        best = run / "reajuste" / "weights" / "best.pt"
        if not best.is_file():
            raise FileNotFoundError(f"No se guardó el mejor checkpoint: {best}")
        report["pruned_val"] = validate(best, device, args.imgsz, run / "podado")
        report["mask_map50_95_loss_points"] = round(100 * (
            report["original_val"]["mask_map50_95"] - report["pruned_val"]["mask_map50_95"]), 2)

        print("Exportando a NCNN...")
        exported = YOLO(str(best)).export(format="ncnn", imgsz=args.imgsz,
                                          batch=1, device="cpu")
        exported = Path(exported).resolve()
        report["pruned_ncnn"] = str(exported)
        report["original_ncnn_mb"] = round(sum(p.stat().st_size for p in ORIGINAL_NCNN.glob("model.ncnn.*")) / 1e6, 2)
        report["pruned_ncnn_mb"] = round(sum(p.stat().st_size for p in exported.glob("model.ncnn.*")) / 1e6, 2)

        report["status"] = "validada_y_exportada"
        save_report()
        images = sorted((DATASET / "valid" / "images").glob("*.jpg"))[:args.benchmark_images]
        print("Midiendo ambos NCNN en la CPU de este ordenador...")
        report["original_pc_cpu"] = benchmark_ncnn(ORIGINAL_NCNN, images, args.imgsz)
        report["pruned_pc_cpu"] = benchmark_ncnn(exported, images, args.imgsz)
        report["status"] = "completada"
        save_report()
        print(json.dumps(report, indent=2, ensure_ascii=False))
    except KeyboardInterrupt:
        report["status"] = "interrumpida_por_usuario"
        save_report()
        print("\nPrueba interrumpida. Puedes iniciar una ejecución nueva con la misma variante.")
        raise SystemExit(130)
    except Exception as exc:
        report["status"] = "error"
        report["error"] = f"{type(exc).__name__}: {exc}"
        save_report()
        raise


if __name__ == "__main__":
    main()
