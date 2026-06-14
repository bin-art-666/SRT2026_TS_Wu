from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

import yaml


def load_config(path: str | Path) -> dict[str, Any]:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    cfg["_config_path"] = str(config_path)
    cfg["_project_root"] = str(config_path.parent.parent)
    return cfg


def parse_config_arg(description: str) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "--config",
        default=None,
        help="Path to a yaml config file.",
    )
    args = parser.parse_args()
    if args.config is None:
        args.config = default_config_path()
    return args


def default_config_path() -> str:
    try:
        import tensorflow as tf

        if tf.config.list_physical_devices("GPU"):
            return "configs/autodl_gpu.yaml"
    except Exception:
        pass
    return "configs/local_cpu.yaml"


def project_path(cfg: dict[str, Any], value: str | Path) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return Path(cfg.get("_project_root", ".")).joinpath(path).resolve()
