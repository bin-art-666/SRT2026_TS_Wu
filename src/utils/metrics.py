from __future__ import annotations

import numpy as np


def dice_score(pred: np.ndarray, gt: np.ndarray, label: int) -> float:
    pred_mask = pred == label
    gt_mask = gt == label
    denom = pred_mask.sum() + gt_mask.sum()
    if denom == 0:
        return 1.0
    return float(2.0 * np.logical_and(pred_mask, gt_mask).sum() / denom)


def brats_region_masks(seg: np.ndarray) -> dict[str, np.ndarray]:
    return {
        "WT": seg > 0,
        "TC": np.logical_or(seg == 1, seg == 3),
        "ET": seg == 3,
    }


def region_dice(pred: np.ndarray, gt: np.ndarray, region: str) -> float:
    pred_mask = brats_region_masks(pred)[region]
    gt_mask = brats_region_masks(gt)[region]
    denom = pred_mask.sum() + gt_mask.sum()
    if denom == 0:
        return 1.0
    return float(2.0 * np.logical_and(pred_mask, gt_mask).sum() / denom)


def hd95_score(pred: np.ndarray, gt: np.ndarray, spacing=None, label: int | None = None) -> float:
    try:
        from medpy.metric.binary import hd95
    except Exception:
        return float("nan")

    pred_mask = pred == label if label is not None else pred.astype(bool)
    gt_mask = gt == label if label is not None else gt.astype(bool)
    if not np.any(pred_mask) and not np.any(gt_mask):
        return 0.0
    if not np.any(pred_mask) or not np.any(gt_mask):
        return float("inf")
    voxelspacing = spacing if spacing is not None else (1.0, 1.0, 1.0)
    return float(hd95(pred_mask, gt_mask, voxelspacing=voxelspacing))
