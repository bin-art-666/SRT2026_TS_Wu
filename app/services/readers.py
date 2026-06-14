from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def read_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


def image_files(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(
        (path for path in root.rglob("*") if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES),
        key=lambda path: str(path),
    )


def train_run_summary(run_dir: Path) -> dict:
    info = read_json(run_dir / "run_info.json")
    return {
        "name": run_dir.name,
        "started_at": info.get("started_at", ""),
        "epochs": info.get("epochs", ""),
        "selected_cases": info.get("selected_cases", ""),
        "train_samples": info.get("train_samples", ""),
        "val_samples": info.get("val_samples", ""),
        "best_val_loss": info.get("best_val_loss", ""),
        "best_model": (run_dir / "best_model.keras").exists(),
        "last_model": (run_dir / "last_model.keras").exists(),
        "path": str(run_dir),
    }


def test_run_summary(test_dir: Path) -> dict:
    info = read_json(test_dir / "test_info.json")
    metrics = info.get("metrics", {})
    return {
        "name": test_dir.name,
        "tested_at": info.get("tested_at", ""),
        "tested_cases": info.get("tested_cases", ""),
        "WT_DSC": metrics.get("WT_DSC", ""),
        "TC_DSC": metrics.get("TC_DSC", ""),
        "ET_DSC": metrics.get("ET_DSC", ""),
        "path": str(test_dir),
    }
