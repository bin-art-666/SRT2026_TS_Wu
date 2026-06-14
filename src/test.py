from __future__ import annotations

import argparse
import csv
from datetime import datetime
import math
import os
from pathlib import Path

import numpy as np
import tensorflow as tf
import yaml

from datasets.brats_dataset import make_eval_dataset
from models.hts_net import custom_objects
from utils.config import load_config, project_path
from utils.io import ensure_dir, save_json
from utils.metrics import hd95_score, region_dice
from utils.visualization import save_metric_charts, save_prediction_preview


def parse_args():
    parser = argparse.ArgumentParser(description="Evaluate a trained HTS-Net checkpoint.")
    parser.add_argument("--config", default="configs/local_cpu.yaml")
    parser.add_argument("--checkpoint", default=None)
    parser.add_argument("--run_dir", default=None)
    return parser.parse_args()


def configure_device() -> dict:
    gpus = tf.config.list_physical_devices("GPU")
    if not gpus:
        print("No GPU detected, using CPU.")
        return {"device": "CPU", "gpus": []}

    names = []
    for gpu in gpus:
        try:
            tf.config.experimental.set_memory_growth(gpu, True)
        except RuntimeError:
            pass
        names.append(gpu.name)
    print(f"Using GPU: {', '.join(names)}")
    return {"device": "GPU", "gpus": names}


def prompt_test_case_count(default_value: int | str | None) -> int | str:
    default_label = "all" if default_value in (None, "") else str(default_value)
    prompt = f"Enter test case count, e.g. 10 or all; press Enter for default [{default_label}]: "
    while True:
        try:
            value = input(prompt).strip()
        except EOFError:
            value = ""
        if not value:
            value = default_label
        if value.lower() == "all":
            return "all"
        try:
            count = int(value)
        except ValueError:
            print("Invalid input. Please enter a positive integer or 'all'.")
            continue
        if count > 0:
            return count
        print("Invalid input. Test case count must be greater than 0.")


def latest_run_dir(cfg: dict) -> Path:
    roots = [
        project_path(cfg, cfg.get("train_result_root", "./result/train")),
        project_path(cfg, cfg.get("result_root", "./result")),
    ]
    candidates = []
    for result_root in roots:
        if not result_root.exists():
            continue
        candidates.extend(
            path
            for path in result_root.iterdir()
            if path.is_dir() and (path / "best_model.keras").exists()
        )
    if not candidates:
        raise FileNotFoundError(
            "No trained run directory with best_model.keras found under result/train or result"
        )
    return sorted(candidates, key=lambda path: path.name)[-1]


def resolve_run_and_checkpoint(cfg: dict, run_dir_arg: str | None, checkpoint_arg: str | None):
    if run_dir_arg:
        run_dir = project_path(cfg, run_dir_arg)
    elif checkpoint_arg:
        run_dir = Path(checkpoint_arg).resolve().parent
    else:
        run_dir = latest_run_dir(cfg)

    checkpoint = Path(checkpoint_arg).resolve() if checkpoint_arg else run_dir / "best_model.keras"
    if not checkpoint.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint}")
    return ensure_dir(run_dir), checkpoint


def create_test_dir(cfg: dict, run_dir: Path) -> Path:
    test_root = ensure_dir(project_path(cfg, cfg.get("test_result_root", "./result/test")))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    test_dir = test_root / f"{run_dir.name}_{timestamp}"
    suffix = 1
    while test_dir.exists():
        test_dir = test_root / f"{run_dir.name}_{timestamp}_{suffix}"
        suffix += 1
    return ensure_dir(test_dir)


def load_run_config(run_dir: Path, cfg: dict) -> dict:
    run_config = run_dir / "run_config.yaml"
    if not run_config.exists():
        return cfg
    current_data_settings = {
        key: cfg.get(key)
        for key in (
            "data_root",
            "max_cases",
            "synthetic_if_empty",
            "synthetic_cases",
            "test_case_count",
            "test_result_root",
            "max_preview_images",
            "save_metric_charts",
        )
        if key in cfg
    }
    with run_config.open("r", encoding="utf-8") as f:
        saved_cfg = yaml.safe_load(f) or {}
    merged = dict(cfg)
    merged.update(saved_cfg)
    merged.update(current_data_settings)
    return merged


def mean_metric(rows: list[dict], key: str) -> float:
    values = [row[key] for row in rows]
    finite_values = [value for value in values if math.isfinite(value)]
    if not finite_values:
        return float("nan")
    return float(np.mean(finite_values))


def main() -> None:
    args = parse_args()
    cfg = load_config(args.config)
    cfg["_project_root"] = str(Path(__file__).parent.resolve())
    device_info = configure_device()
    run_dir, checkpoint = resolve_run_and_checkpoint(cfg, args.run_dir, args.checkpoint)
    cfg = load_run_config(run_dir, cfg)
    cfg["_project_root"] = str(Path(__file__).parent.resolve())
    test_dir = create_test_dir(cfg, run_dir)

    test_case_count = prompt_test_case_count(cfg.get("test_case_count", "all"))
    cfg["test_case_count"] = test_case_count
    data_root = project_path(cfg, cfg["data_root"])
    eval_ds, _, dataset_info = make_eval_dataset(
        data_root=data_root,
        patch_size=cfg["patch_size"],
        modalities=list(cfg.get("modalities", ["Flair", "T2", "T1", "T1c"])),
        num_classes=int(cfg.get("num_classes", 4)),
        batch_size=int(cfg.get("batch_size", 1)),
        synthetic_if_empty=bool(cfg.get("synthetic_if_empty", False)),
        synthetic_cases=int(cfg.get("synthetic_cases", 2)),
        case_count=test_case_count,
        max_cases=cfg.get("max_cases"),
        preprocess_mode=str(cfg.get("preprocess_mode", "crop_or_pad")),
        n4_bias_correction=bool(cfg.get("n4_bias_correction", False)),
    )

    model = tf.keras.models.load_model(checkpoint, custom_objects=custom_objects(), compile=False)
    rows = []
    image_dir = ensure_dir(test_dir / "images")
    saved_preview_count = 0
    max_preview_images = int(cfg.get("max_preview_images", 5))
    batch_size = int(cfg.get("batch_size", 1))
    test_case_ids = dataset_info.get("test_case_ids", [])
    for batch_index, (images, labels) in enumerate(eval_ds):
        probs = model.predict(images, verbose=0)
        pred = np.argmax(probs, axis=-1)
        gt = np.argmax(labels.numpy(), axis=-1)
        for item_index in range(pred.shape[0]):
            case_index = batch_index * batch_size + item_index
            case_id = test_case_ids[case_index] if case_index < len(test_case_ids) else f"case_{case_index}"
            row = {"case": case_id}
            for region in ("WT", "TC", "ET"):
                row[f"{region}_DSC"] = region_dice(pred[item_index], gt[item_index], region)
                row[f"{region}_HD95"] = hd95_score(
                    _region_mask(pred[item_index], region),
                    _region_mask(gt[item_index], region),
                )
            rows.append(row)
            if saved_preview_count < max_preview_images:
                preview_path = image_dir / f"batch{batch_index}_item{item_index}.png"
                save_prediction_preview(
                    images[item_index].numpy(),
                    labels[item_index].numpy(),
                    pred[item_index],
                    preview_path,
                    row["case"],
                )
                saved_preview_count += 1

    csv_path = test_dir / "results.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    means = {
        key: mean_metric(rows, key)
        for key in rows[0]
        if key != "case"
    }
    chart_paths = {}
    if bool(cfg.get("save_metric_charts", True)):
        chart_paths = save_metric_charts(rows, image_dir)
    test_info = {
        "tested_at": datetime.now().isoformat(timespec="seconds"),
        "device": device_info,
        "config": str(Path(args.config)),
        "train_run_dir": str(run_dir),
        "test_dir": str(test_dir),
        "checkpoint": str(checkpoint),
        "data_root": str(data_root),
        "preprocess_mode": str(cfg.get("preprocess_mode", "crop_or_pad")),
        "n4_bias_correction": bool(cfg.get("n4_bias_correction", False)),
        "discovered_cases": dataset_info["total_cases"],
        "available_cases": dataset_info["available_cases"],
        "tested_cases": dataset_info["tested_cases"],
        "test_case_count": dataset_info["test_case_count"],
        "test_case_ids": dataset_info["test_case_ids"],
        "results_csv": str(csv_path),
        "preview_image_dir": str(image_dir),
        "preview_image_count": saved_preview_count,
        "metric_charts": chart_paths,
        "metrics": means,
    }
    save_json(test_dir / "test_info.json", test_info)

    print(f"Saved results to {csv_path}")
    print(f"Saved test info to {test_dir / 'test_info.json'}")
    print(f"Saved preview images to {image_dir}")
    for key, value in means.items():
        print(f"{key}: {value:.4f}")


def _region_mask(seg: np.ndarray, region: str) -> np.ndarray:
    if region == "WT":
        return (seg > 0).astype(np.uint8)
    if region == "TC":
        return np.logical_or(seg == 1, seg == 3).astype(np.uint8)
    if region == "ET":
        return (seg == 3).astype(np.uint8)
    raise ValueError(region)


if __name__ == "__main__":
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    main()
