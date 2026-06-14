from __future__ import annotations

import argparse
import os
from pathlib import Path

import numpy as np
import tensorflow as tf

from datasets.brats_dataset import BratsCase, load_image
from models.hts_net import custom_objects
from utils.config import load_config, project_path
from utils.io import ensure_dir


def parse_args():
    parser = argparse.ArgumentParser(description="Run inference for one BraTS-style case.")
    parser.add_argument("--config", default="configs/local_cpu.yaml")
    parser.add_argument("--checkpoint", default=None)
    parser.add_argument("--case_dir", required=True)
    parser.add_argument("--output", default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = load_config(args.config)
    case_dir = Path(args.case_dir)
    modalities = list(cfg.get("modalities", ["Flair", "T2", "T1", "T1c"]))
    files = {path.name.lower(): path for path in case_dir.iterdir() if path.is_file()}
    modality_paths = {}
    for modality in modalities:
        key = modality.lower()
        matches = [path for name, path in files.items() if key in name or (key == "t1c" and "t1ce" in name)]
        if not matches:
            raise FileNotFoundError(f"Missing modality {modality} in {case_dir}")
        modality_paths[modality] = matches[0]

    case = BratsCase(case_dir.name, modality_paths, None)
    image = load_image(
        case,
        tuple(cfg["patch_size"]),
        modalities,
    )

    checkpoint = args.checkpoint or str(project_path(cfg, cfg.get("checkpoint_dir", "./checkpoints")) / "best_model.keras")
    model = tf.keras.models.load_model(checkpoint, custom_objects=custom_objects(), compile=False)
    pred = np.argmax(model.predict(image[None, ...], verbose=0)[0], axis=-1).astype(np.uint8)

    output = Path(args.output) if args.output else project_path(cfg, cfg.get("results_dir", "./results")) / f"{case_dir.name}_pred.npy"
    ensure_dir(output.parent)
    np.save(output, pred)
    print(f"Saved prediction to {output}")


if __name__ == "__main__":
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    main()
