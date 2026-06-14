from __future__ import annotations

from pathlib import Path

import numpy as np

from utils.io import ensure_dir


CLASS_COLORS = np.array(
    [
        [0.0, 0.0, 0.0],
        [0.95, 0.20, 0.20],
        [0.20, 0.75, 0.25],
        [0.20, 0.45, 1.00],
    ],
    dtype=np.float32,
)


def save_training_curves(history: dict, output_path: str | Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_path = Path(output_path)
    ensure_dir(output_path.parent)

    fig, ax = plt.subplots(figsize=(8, 5), dpi=140)
    if history.get("loss"):
        ax.plot(history["loss"], label="train loss", linewidth=2)
    if history.get("val_loss"):
        ax.plot(history["val_loss"], label="val loss", linewidth=2)
    ax.set_title("Training Loss")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Loss")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def save_prediction_preview(
    image: np.ndarray,
    label: np.ndarray,
    pred: np.ndarray,
    output_path: str | Path,
    title: str,
) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_path = Path(output_path)
    ensure_dir(output_path.parent)

    image = np.asarray(image)
    label = _to_label_map(np.asarray(label))
    pred = _to_label_map(np.asarray(pred))
    slice_index = _best_slice(label, pred)

    base = _normalize_slice(image[slice_index, ..., 0])
    label_rgb = _label_to_rgb(label[slice_index])
    pred_rgb = _label_to_rgb(pred[slice_index])
    overlay = _overlay(base, pred_rgb, pred[slice_index] > 0)

    fig, axes = plt.subplots(1, 4, figsize=(13, 4), dpi=140)
    panels = [
        ("image", base, "gray"),
        ("ground truth", label_rgb, None),
        ("prediction", pred_rgb, None),
        ("overlay", overlay, None),
    ]
    for ax, (name, data, cmap) in zip(axes, panels):
        ax.imshow(data, cmap=cmap)
        ax.set_title(name)
        ax.axis("off")
    fig.suptitle(f"{title} | slice {slice_index}")
    fig.tight_layout()
    fig.savefig(output_path)
    plt.close(fig)


def save_metric_charts(rows: list[dict], output_dir: str | Path) -> dict[str, str]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    output_dir = ensure_dir(output_dir)
    regions = ("WT", "TC", "ET")
    chart_paths = {
        "metrics_summary": output_dir / "metrics_summary.png",
        "metrics_per_case": output_dir / "metrics_per_case.png",
        "metrics_distribution": output_dir / "metrics_distribution.png",
    }

    summary_dsc = [_finite_mean([row[f"{region}_DSC"] for row in rows]) for region in regions]
    summary_hd95 = [_finite_mean([row[f"{region}_HD95"] for row in rows]) for region in regions]

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), dpi=140)
    axes[0].bar(regions, summary_dsc, color=["#4c78a8", "#59a14f", "#e15759"])
    axes[0].set_title("Mean DSC")
    axes[0].set_ylim(0.0, 1.0)
    axes[0].grid(True, axis="y", alpha=0.3)
    axes[1].bar(regions, summary_hd95, color=["#4c78a8", "#59a14f", "#e15759"])
    axes[1].set_title("Mean HD95")
    axes[1].grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(chart_paths["metrics_summary"])
    plt.close(fig)

    case_labels = [str(row["case"]) for row in rows]
    x = np.arange(len(rows))
    width = 0.25
    fig_width = max(10, min(24, 0.5 * len(rows) + 6))
    fig, axes = plt.subplots(2, 1, figsize=(fig_width, 8), dpi=140, sharex=True)
    for offset, region in zip((-width, 0.0, width), regions):
        axes[0].bar(x + offset, [_finite_or_nan(row[f"{region}_DSC"]) for row in rows], width, label=region)
        axes[1].bar(x + offset, [_finite_or_nan(row[f"{region}_HD95"]) for row in rows], width, label=region)
    axes[0].set_title("DSC per case")
    axes[0].set_ylim(0.0, 1.0)
    axes[0].grid(True, axis="y", alpha=0.3)
    axes[1].set_title("HD95 per case")
    axes[1].grid(True, axis="y", alpha=0.3)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(case_labels, rotation=45, ha="right")
    for ax in axes:
        ax.legend()
    fig.tight_layout()
    fig.savefig(chart_paths["metrics_per_case"])
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(10, 4), dpi=140)
    for region in regions:
        dsc_values = _finite_values([row[f"{region}_DSC"] for row in rows])
        hd95_values = _finite_values([row[f"{region}_HD95"] for row in rows])
        if dsc_values:
            axes[0].hist(dsc_values, bins=min(10, max(3, len(dsc_values))), alpha=0.5, label=region)
        if hd95_values:
            axes[1].hist(hd95_values, bins=min(10, max(3, len(hd95_values))), alpha=0.5, label=region)
    axes[0].set_title("DSC distribution")
    axes[0].set_xlim(0.0, 1.0)
    axes[0].grid(True, alpha=0.3)
    axes[1].set_title("HD95 distribution")
    axes[1].grid(True, alpha=0.3)
    for ax in axes:
        ax.legend()
    fig.tight_layout()
    fig.savefig(chart_paths["metrics_distribution"])
    plt.close(fig)

    return {key: str(path) for key, path in chart_paths.items()}


def _finite_values(values) -> list[float]:
    result = []
    for value in values:
        value = float(value)
        if np.isfinite(value):
            result.append(value)
    return result


def _finite_mean(values) -> float:
    finite_values = _finite_values(values)
    if not finite_values:
        return float("nan")
    return float(np.mean(finite_values))


def _finite_or_nan(value) -> float:
    value = float(value)
    if np.isfinite(value):
        return value
    return float("nan")


def _to_label_map(mask: np.ndarray) -> np.ndarray:
    if mask.ndim == 4:
        return np.argmax(mask, axis=-1).astype(np.uint8)
    return mask.astype(np.uint8)


def _best_slice(label: np.ndarray, pred: np.ndarray) -> int:
    activity = np.sum(label > 0, axis=(1, 2)) + np.sum(pred > 0, axis=(1, 2))
    if np.any(activity > 0):
        return int(np.argmax(activity))
    return int(label.shape[0] // 2)


def _normalize_slice(image_slice: np.ndarray) -> np.ndarray:
    image_slice = image_slice.astype(np.float32)
    low, high = np.percentile(image_slice, [1, 99])
    if high <= low:
        return np.zeros_like(image_slice, dtype=np.float32)
    return np.clip((image_slice - low) / (high - low), 0.0, 1.0)


def _label_to_rgb(label: np.ndarray) -> np.ndarray:
    clipped = np.clip(label, 0, len(CLASS_COLORS) - 1)
    return CLASS_COLORS[clipped]


def _overlay(base: np.ndarray, color: np.ndarray, mask: np.ndarray) -> np.ndarray:
    rgb = np.repeat(base[..., None], 3, axis=-1)
    rgb[mask] = 0.45 * rgb[mask] + 0.55 * color[mask]
    return np.clip(rgb, 0.0, 1.0)
