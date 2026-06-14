from __future__ import annotations

from datetime import datetime
import os
from pathlib import Path
import re

import tensorflow as tf
import yaml

from datasets.brats_dataset import make_dataset
from losses.dice_loss import dice_ce_loss, soft_dice_loss
from models.hts_net import model_from_config
from utils.config import load_config, parse_config_arg, project_path
from utils.io import ensure_dir, save_json
from utils.seed import set_seed
from utils.visualization import save_prediction_preview, save_training_curves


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


def prompt_dataset_fraction(default_value: float) -> float:
    prompt = "Enter training dataset fraction (0-1), e.g. 0.2 means 20%; press Enter for default: "
    while True:
        try:
            value = input(prompt).strip()
        except EOFError:
            value = ""
        if not value:
            fraction = float(default_value)
        else:
            try:
                fraction = float(value)
            except ValueError:
                print("Invalid input. Please enter a decimal between 0 and 1, for example 0.2.")
                continue
        if 0.0 < fraction <= 1.0:
            return fraction
        print("Invalid input. Dataset fraction must be greater than 0 and less than or equal to 1.")


def create_run_dir(cfg: dict) -> Path:
    result_root = ensure_dir(project_path(cfg, cfg.get("train_result_root", "./result/train")))
    dataset_name = str(cfg.get("run_name") or project_path(cfg, cfg["data_root"]).name or "run")
    dataset_name = re.sub(r"[^A-Za-z0-9_.-]+", "_", dataset_name).strip("_") or "run"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = result_root / f"{dataset_name}_{timestamp}"
    suffix = 1
    while run_dir.exists():
        run_dir = result_root / f"{dataset_name}_{timestamp}_{suffix}"
        suffix += 1
    return ensure_dir(run_dir)


def save_run_config(path: Path, cfg: dict) -> None:
    serializable_cfg = {key: value for key, value in cfg.items() if not key.startswith("_")}
    with path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(serializable_cfg, f, allow_unicode=True, sort_keys=False)


def metric_value(history: dict, key: str, mode: str = "last"):
    values = history.get(key) or []
    if not values:
        return None
    value = values[-1] if mode == "last" else min(values)
    return float(value)


def loss_from_config(cfg: dict):
    loss_name = str(cfg.get("loss", "dice")).lower()
    if loss_name in ("dice", "soft_dice", "dice_loss"):
        return soft_dice_loss
    if loss_name in ("dice_ce", "dice_ce_loss"):
        return dice_ce_loss
    raise ValueError(f"Unsupported loss: {loss_name}")


def main() -> None:
    started_at = datetime.now()
    args = parse_config_arg("Train HTS-Net on BraTS-style data.")
    cfg = load_config(args.config)
    set_seed(int(cfg.get("seed", 42)))
    device_info = configure_device()
    dataset_fraction = prompt_dataset_fraction(float(cfg.get("dataset_fraction", 1.0)))
    cfg["dataset_fraction"] = dataset_fraction
    run_dir = create_run_dir(cfg)
    save_run_config(run_dir / "run_config.yaml", cfg)

    data_root = project_path(cfg, cfg["data_root"])
    train_ds, val_ds, cases, dataset_info = make_dataset(
        data_root=data_root,
        patch_size=cfg["patch_size"],
        modalities=list(cfg.get("modalities", ["Flair", "T2", "T1", "T1c"])),
        num_classes=int(cfg.get("num_classes", 4)),
        batch_size=int(cfg.get("batch_size", 1)),
        validation_split=float(cfg.get("validation_split", 0.2)),
        augmentation=bool(cfg.get("augmentation", False)),
        synthetic_if_empty=bool(cfg.get("synthetic_if_empty", False)),
        synthetic_cases=int(cfg.get("synthetic_cases", 2)),
        max_cases=cfg.get("max_cases"),
        dataset_fraction=dataset_fraction,
        preprocess_mode=str(cfg.get("preprocess_mode", "crop_or_pad")),
        n4_bias_correction=bool(cfg.get("n4_bias_correction", False)),
        repeat=True,
    )

    model = model_from_config(cfg)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=float(cfg.get("learning_rate", 0.0005))),
        loss=loss_from_config(cfg),
        metrics=[soft_dice_loss],
    )

    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(run_dir / "best_model.keras"),
            monitor="val_loss",
            save_best_only=True,
            save_weights_only=False,
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=10,
            min_lr=1e-7,
            verbose=1,
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss",
            patience=50,
            restore_best_weights=True,
            verbose=1,
        ),
        tf.keras.callbacks.CSVLogger(str(run_dir / "training_log.csv")),
    ]

    print(
        f"Discovered {dataset_info['total_cases']} real cases. "
        f"Using {dataset_info['selected_cases']} cases. Synthetic mode: {not bool(cases)}"
    )
    print(f"Run directory: {run_dir}")
    if bool(cfg.get("print_summary", False)):
        model.summary()
    with (run_dir / "model_summary.txt").open("w", encoding="utf-8") as f:
        model.summary(print_fn=lambda line: f.write(line + "\n"))
    history = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=int(cfg.get("epochs", 2)),
        steps_per_epoch=dataset_info["steps_per_epoch"],
        validation_steps=dataset_info["validation_steps"],
        callbacks=callbacks,
    )
    last_model_path = run_dir / "last_model.keras"
    model.save(last_model_path)
    image_dir = ensure_dir(run_dir / "images")
    training_curve_path = image_dir / "training_loss.png"
    save_training_curves(history.history, training_curve_path)
    preview_path = image_dir / "validation_preview.png"
    preview_error = None
    try:
        sample_images, sample_labels = next(iter(val_ds.take(1)))
        sample_probs = model.predict(sample_images, verbose=0)
        sample_pred = tf.argmax(sample_probs, axis=-1).numpy()
        save_prediction_preview(
            sample_images[0].numpy(),
            sample_labels[0].numpy(),
            sample_pred[0],
            preview_path,
            "Validation preview after training",
        )
    except Exception as exc:
        preview_error = str(exc)

    run_info = {
        "started_at": started_at.isoformat(timespec="seconds"),
        "ended_at": datetime.now().isoformat(timespec="seconds"),
        "device": device_info,
        "config": str(Path(args.config)),
        "data_root": str(data_root),
        "run_dir": str(run_dir),
        "dataset_fraction": dataset_fraction,
        "discovered_cases": dataset_info["total_cases"],
        "selected_cases": dataset_info["selected_cases"],
        "train_samples": dataset_info["train_samples"],
        "val_samples": dataset_info["val_samples"],
        "steps_per_epoch": dataset_info["steps_per_epoch"],
        "validation_steps": dataset_info["validation_steps"],
        "epochs": int(cfg.get("epochs", 2)),
        "batch_size": int(cfg.get("batch_size", 1)),
        "patch_size": list(cfg["patch_size"]),
        "loss": str(cfg.get("loss", "dice")),
        "preprocess_mode": str(cfg.get("preprocess_mode", "crop_or_pad")),
        "n4_bias_correction": bool(cfg.get("n4_bias_correction", False)),
        "final_loss": metric_value(history.history, "loss"),
        "final_val_loss": metric_value(history.history, "val_loss"),
        "best_val_loss": metric_value(history.history, "val_loss", mode="best"),
        "best_model_path": str(run_dir / "best_model.keras"),
        "last_model_path": str(last_model_path),
        "training_log_path": str(run_dir / "training_log.csv"),
        "training_curve_path": str(training_curve_path),
        "validation_preview_path": str(preview_path) if preview_error is None else None,
        "validation_preview_error": preview_error,
    }
    save_json(run_dir / "run_info.json", run_info)
    print(f"Saved training run to {run_dir}")


if __name__ == "__main__":
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    main()
