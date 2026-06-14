from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
from typing import Iterable
import re

import numpy as np
import tensorflow as tf

from utils.io import normalize_nonzero

MODALITY_MAP = {
    "flair": "Flair",
    "t1ce": "T1c",
    "t1c": "T1c",
    "t2": "T2",
    "t1": "T1",
}

LABEL_KEYS = ("seg", "label", "mask", "gt")


@dataclass(frozen=True)
class BratsCase:
    case_id: str
    modalities: dict[str, Path]
    label: Path | None
    h5_slices: tuple[Path, ...] = ()


def _load_nifti(path: Path, n4_bias_correction: bool = False) -> np.ndarray:
    try:
        import nibabel as nib

        if not n4_bias_correction:
            return np.asarray(nib.load(str(path)).get_fdata(), dtype=np.float32)
    except Exception:
        pass

    import SimpleITK as sitk

    image = sitk.ReadImage(str(path), sitk.sitkFloat32)
    if n4_bias_correction:
        mask = sitk.OtsuThreshold(image, 0, 1, 200)
        image = sitk.N4BiasFieldCorrectionImageFilter().Execute(image, mask)
    return sitk.GetArrayFromImage(image).astype(np.float32)


def _load_volume(path: Path, n4_bias_correction: bool = False) -> np.ndarray:
    suffix = "".join(path.suffixes).lower()
    if suffix.endswith(".nii") or suffix.endswith(".nii.gz"):
        return _load_nifti(path, n4_bias_correction=n4_bias_correction)
    if suffix.endswith(".npy"):
        return np.load(path).astype(np.float32)
    if suffix.endswith(".npz"):
        data = np.load(path)
        key = data.files[0]
        return data[key].astype(np.float32)
    raise ValueError(f"Unsupported volume format: {path}")


def _read_h5_slice(path: Path):
    import h5py

    with h5py.File(path, "r") as f:
        image = np.asarray(f["image"], dtype=np.float32)
        mask = np.asarray(f["mask"], dtype=np.uint8)
    return image, mask


def _canonical_modality(name: str) -> str | None:
    low = name.lower()
    for key, value in MODALITY_MAP.items():
        if key in low:
            return value
    return None


def _is_label(name: str) -> bool:
    low = name.lower()
    return any(key in low for key in LABEL_KEYS)


def discover_cases(data_root: str | Path, modalities: Iterable[str]) -> list[BratsCase]:
    root = Path(data_root)
    if not root.exists():
        return []

    h5_cases = discover_h5_cases(root)
    if h5_cases:
        return h5_cases

    modalities = list(modalities)
    patterns = ("*.nii", "*.nii.gz", "*.npy", "*.npz")
    candidates: list[Path] = []
    for pattern in patterns:
        candidates.extend(root.rglob(pattern))

    by_dir: dict[Path, list[Path]] = {}
    for path in candidates:
        by_dir.setdefault(path.parent, []).append(path)

    cases: list[BratsCase] = []
    for case_dir, files in sorted(by_dir.items()):
        found: dict[str, Path] = {}
        label: Path | None = None
        for path in files:
            if _is_label(path.name):
                label = path
                continue
            modality = _canonical_modality(path.name)
            if modality in modalities:
                found[modality] = path
        if all(modality in found for modality in modalities) and label is not None:
            cases.append(BratsCase(case_dir.name, found, label))
    return cases


def discover_h5_cases(root: Path) -> list[BratsCase]:
    pattern = re.compile(r"volume_(\d+)_slice_(\d+)\.h5$", re.IGNORECASE)
    grouped: dict[int, list[tuple[int, Path]]] = {}
    for path in root.rglob("*.h5"):
        match = pattern.search(path.name)
        if not match:
            continue
        volume_id = int(match.group(1))
        slice_id = int(match.group(2))
        grouped.setdefault(volume_id, []).append((slice_id, path))

    cases = []
    for volume_id, items in sorted(grouped.items()):
        ordered = tuple(path for _, path in sorted(items, key=lambda item: item[0]))
        if ordered:
            cases.append(BratsCase(case_id=f"volume_{volume_id}", modalities={}, label=None, h5_slices=ordered))
    return cases


def center_crop_or_pad(volume: np.ndarray, shape: tuple[int, int, int]) -> np.ndarray:
    result = np.zeros(shape, dtype=volume.dtype)
    src_slices = []
    dst_slices = []
    for src, dst in zip(volume.shape[:3], shape):
        crop = min(src, dst)
        src_start = max((src - crop) // 2, 0)
        dst_start = max((dst - crop) // 2, 0)
        src_slices.append(slice(src_start, src_start + crop))
        dst_slices.append(slice(dst_start, dst_start + crop))
    result[tuple(dst_slices)] = volume[tuple(src_slices)]
    return result


def resize_to_shape(volume: np.ndarray, shape: tuple[int, ...], order: int) -> np.ndarray:
    from scipy.ndimage import zoom

    factors = [target / source for target, source in zip(shape, volume.shape[: len(shape)])]
    if volume.ndim > len(shape):
        factors.extend([1.0] * (volume.ndim - len(shape)))
    return zoom(volume, factors, order=order).astype(volume.dtype, copy=False)


def spatial_transform(volume: np.ndarray, shape: tuple[int, int, int], mode: str, order: int):
    if mode == "resize":
        return resize_to_shape(volume, shape, order=order)
    if mode == "crop_or_pad":
        return center_crop_or_pad(volume, shape)
    raise ValueError(f"Unsupported preprocess_mode: {mode}")


def load_case(
    case: BratsCase,
    patch_size: tuple[int, int, int],
    modalities: list[str],
    num_classes: int,
    preprocess_mode: str = "crop_or_pad",
    n4_bias_correction: bool = False,
):
    if case.h5_slices:
        return load_h5_case(case, patch_size, num_classes, preprocess_mode=preprocess_mode)

    image = load_image(case, patch_size, modalities, preprocess_mode, n4_bias_correction)
    if case.label is None:
        raise ValueError(f"Case {case.case_id} does not include a label")
    label = spatial_transform(_load_volume(case.label), patch_size, preprocess_mode, order=0).astype(np.int32)
    label = np.where(label == 4, 3, label)
    label = np.clip(label, 0, num_classes - 1)
    one_hot = tf.one_hot(label, depth=num_classes).numpy().astype(np.float32)
    return image, one_hot


def load_h5_case(
    case: BratsCase,
    patch_size: tuple[int, int, int],
    num_classes: int,
    preprocess_mode: str = "crop_or_pad",
):
    _, height, width = patch_size
    slices = case.h5_slices if preprocess_mode == "resize" else _center_select(case.h5_slices, patch_size[0])
    images = []
    labels = []
    for path in slices:
        image_2d, mask_2d = _read_h5_slice(path)
        if preprocess_mode == "resize":
            images.append(image_2d)
        else:
            images.append(center_crop_or_pad(image_2d, (height, width, image_2d.shape[-1])))
        label = _h5_mask_to_label(mask_2d, num_classes)
        if preprocess_mode == "resize":
            labels.append(label)
        else:
            labels.append(center_crop_or_pad(label, (height, width)))

    while len(images) < patch_size[0]:
        images.append(np.zeros_like(images[-1]))
        labels.append(np.zeros_like(labels[-1]))

    image = np.stack(images, axis=0).astype(np.float32)
    if preprocess_mode == "resize":
        image = resize_to_shape(image, (*patch_size, image.shape[-1]), order=1)
    for channel in range(image.shape[-1]):
        image[..., channel] = normalize_nonzero(image[..., channel])
    label = np.stack(labels, axis=0).astype(np.int32)
    if preprocess_mode == "resize":
        label = resize_to_shape(label, patch_size, order=0).astype(np.int32)
    one_hot = tf.one_hot(label, depth=num_classes).numpy().astype(np.float32)
    return image, one_hot


def _center_select(paths: tuple[Path, ...], count: int) -> tuple[Path, ...]:
    if len(paths) <= count:
        return paths
    start = max((len(paths) - count) // 2, 0)
    return paths[start : start + count]


def _h5_mask_to_label(mask: np.ndarray, num_classes: int) -> np.ndarray:
    if mask.ndim == 2:
        label = mask.astype(np.int32)
    elif mask.shape[-1] == 1:
        label = mask[..., 0].astype(np.int32)
    else:
        foreground = np.any(mask > 0, axis=-1)
        label = np.argmax(mask, axis=-1).astype(np.int32) + 1
        label = np.where(foreground, label, 0)
    return np.clip(label, 0, num_classes - 1)


def load_image(
    case: BratsCase,
    patch_size: tuple[int, int, int],
    modalities: list[str],
    preprocess_mode: str = "crop_or_pad",
    n4_bias_correction: bool = False,
):
    channels = []
    for modality in modalities:
        volume = spatial_transform(
            _load_volume(case.modalities[modality], n4_bias_correction=n4_bias_correction),
            patch_size,
            preprocess_mode,
            order=1,
        )
        channels.append(normalize_nonzero(volume))
    return np.stack(channels, axis=-1).astype(np.float32)


def _synthetic_case(index: int, patch_size: tuple[int, int, int], num_classes: int):
    rng = np.random.default_rng(index)
    image = rng.normal(0.0, 0.15, size=(*patch_size, 4)).astype(np.float32)
    label = np.zeros(patch_size, dtype=np.int32)
    zz, yy, xx = np.indices(patch_size)
    center = np.array(patch_size) // 2 + rng.integers(-3, 4, size=3)
    radius = max(3, min(patch_size) // 5)
    dist = ((zz - center[0]) ** 2 + (yy - center[1]) ** 2 + (xx - center[2]) ** 2) ** 0.5
    label[dist < radius] = 1
    label[dist < radius * 0.65] = 2
    if num_classes > 3:
        label[dist < radius * 0.35] = 3
    for channel in range(4):
        image[..., channel] += (label > 0) * (0.3 + 0.1 * channel)
    return image, tf.one_hot(label, depth=num_classes).numpy().astype(np.float32)


def make_dataset(
    data_root: str | Path,
    patch_size: Iterable[int],
    modalities: list[str],
    num_classes: int,
    batch_size: int,
    validation_split: float = 0.2,
    augmentation: bool = False,
    synthetic_if_empty: bool = False,
    synthetic_cases: int = 2,
    max_cases: int | None = None,
    dataset_fraction: float = 1.0,
    preprocess_mode: str = "crop_or_pad",
    n4_bias_correction: bool = False,
    repeat: bool = False,
):
    patch_size = tuple(int(v) for v in patch_size)
    dataset_fraction = float(dataset_fraction)
    if not 0.0 < dataset_fraction <= 1.0:
        raise ValueError("dataset_fraction must be in the range (0, 1].")

    cases = discover_cases(data_root, modalities)
    total_cases = len(cases)
    if cases and dataset_fraction < 1.0:
        selected_count = max(1, math.ceil(total_cases * dataset_fraction))
        cases = cases[:selected_count]
    if max_cases is not None and max_cases > 0:
        cases = cases[: int(max_cases)]

    if cases:
        if len(cases) == 1:
            train_items = cases
            val_items = cases
        else:
            split_at = max(1, int(round(len(cases) * (1.0 - validation_split))))
            if split_at >= len(cases):
                split_at = max(1, len(cases) - 1)
            train_items = cases[:split_at]
            val_items = cases[split_at:] or cases[:1]
    elif synthetic_if_empty:
        samples = [_synthetic_case(i, patch_size, num_classes) for i in range(synthetic_cases)]
        if len(samples) == 1:
            train_samples = samples
            val_samples = samples
        else:
            split_at = max(1, int(round(len(samples) * (1.0 - validation_split))))
            if split_at >= len(samples):
                split_at = max(1, len(samples) - 1)
            train_samples = samples[:split_at]
            val_samples = samples[split_at:] or samples[:1]
    else:
        raise FileNotFoundError(
            f"No complete BraTS cases found under {data_root}. "
            "Please check that data_root exists on this machine and contains files like "
            "volume_1_slice_0.h5, or BraTS case folders with four modalities and a label."
        )

    output_signature = (
        tf.TensorSpec(shape=(*patch_size, len(modalities)), dtype=tf.float32),
        tf.TensorSpec(shape=(*patch_size, num_classes), dtype=tf.float32),
    )

    def real_generator(items):
        for case in items:
            yield load_case(
                case,
                patch_size,
                modalities,
                num_classes,
                preprocess_mode=preprocess_mode,
                n4_bias_correction=n4_bias_correction,
            )

    def synthetic_generator(items):
        for image, label in items:
            yield image, label

    def to_dataset(items, training: bool, real_cases: bool):
        if real_cases:
            dataset = tf.data.Dataset.from_generator(
                lambda: real_generator(items),
                output_signature=output_signature,
            )
        else:
            dataset = tf.data.Dataset.from_generator(
                lambda: synthetic_generator(items),
                output_signature=output_signature,
            )
        if training:
            dataset = dataset.shuffle(len(items), reshuffle_each_iteration=True)
        if training and augmentation:
            dataset = dataset.map(_augment, num_parallel_calls=tf.data.AUTOTUNE)
        if repeat:
            dataset = dataset.repeat()
        return dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)

    def sample_count(name: str) -> int:
        return len(train_items if name == "train" else val_items) if cases else len(train_samples if name == "train" else val_samples)

    def to_legacy_dataset(items, training: bool):
        images = np.stack([item[0] for item in items], axis=0)
        labels = np.stack([item[1] for item in items], axis=0)
        dataset = tf.data.Dataset.from_tensor_slices((images, labels))
        if training:
            dataset = dataset.shuffle(len(items), reshuffle_each_iteration=True)
        if training and augmentation:
            dataset = dataset.map(_augment, num_parallel_calls=tf.data.AUTOTUNE)
        if repeat:
            dataset = dataset.repeat()
        return dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)

    train_samples_count = sample_count("train")
    val_samples_count = sample_count("val")
    metadata = {
        "total_cases": total_cases,
        "selected_cases": len(cases),
        "dataset_fraction": dataset_fraction,
        "train_samples": train_samples_count,
        "val_samples": val_samples_count,
        "steps_per_epoch": math.ceil(train_samples_count / batch_size),
        "validation_steps": math.ceil(val_samples_count / batch_size),
        "preprocess_mode": preprocess_mode,
        "n4_bias_correction": n4_bias_correction,
    }
    if cases:
        return to_dataset(train_items, True, True), to_dataset(val_items, False, True), cases, metadata
    return to_legacy_dataset(train_samples, True), to_legacy_dataset(val_samples, False), cases, metadata


def make_eval_dataset(
    data_root: str | Path,
    patch_size: Iterable[int],
    modalities: list[str],
    num_classes: int,
    batch_size: int,
    case_count: int | str | None = None,
    synthetic_if_empty: bool = False,
    synthetic_cases: int = 2,
    max_cases: int | None = None,
    preprocess_mode: str = "crop_or_pad",
    n4_bias_correction: bool = False,
):
    patch_size = tuple(int(v) for v in patch_size)
    cases = discover_cases(data_root, modalities)
    total_cases = len(cases)
    if max_cases is not None and max_cases > 0:
        cases = cases[: int(max_cases)]

    if cases:
        selected_cases = _select_eval_cases(cases, case_count)
        output_signature = (
            tf.TensorSpec(shape=(*patch_size, len(modalities)), dtype=tf.float32),
            tf.TensorSpec(shape=(*patch_size, num_classes), dtype=tf.float32),
        )

        def real_generator():
            for case in selected_cases:
                yield load_case(
                    case,
                    patch_size,
                    modalities,
                    num_classes,
                    preprocess_mode=preprocess_mode,
                    n4_bias_correction=n4_bias_correction,
                )

        dataset = tf.data.Dataset.from_generator(real_generator, output_signature=output_signature)
        dataset = dataset.batch(batch_size).prefetch(tf.data.AUTOTUNE)
        metadata = {
            "total_cases": total_cases,
            "available_cases": len(cases),
            "tested_cases": len(selected_cases),
            "test_case_count": "all" if _is_all_case_count(case_count) else len(selected_cases),
            "test_case_ids": [case.case_id for case in selected_cases],
            "preprocess_mode": preprocess_mode,
            "n4_bias_correction": n4_bias_correction,
        }
        return dataset, selected_cases, metadata

    if not synthetic_if_empty:
        raise FileNotFoundError(
            f"No complete BraTS cases found under {data_root}. "
            "Please check that data_root exists on this machine and contains files like "
            "volume_1_slice_0.h5, or BraTS case folders with four modalities and a label."
        )

    samples = [_synthetic_case(i, patch_size, num_classes) for i in range(synthetic_cases)]
    selected_count = _resolve_case_count(case_count, len(samples))
    selected_samples = samples[:selected_count]
    images = np.stack([item[0] for item in selected_samples], axis=0)
    labels = np.stack([item[1] for item in selected_samples], axis=0)
    dataset = tf.data.Dataset.from_tensor_slices((images, labels)).batch(batch_size).prefetch(tf.data.AUTOTUNE)
    synthetic_case_ids = [f"synthetic_{index}" for index in range(selected_count)]
    metadata = {
        "total_cases": 0,
        "available_cases": len(samples),
        "tested_cases": selected_count,
        "test_case_count": "all" if _is_all_case_count(case_count) else selected_count,
        "test_case_ids": synthetic_case_ids,
        "preprocess_mode": preprocess_mode,
        "n4_bias_correction": n4_bias_correction,
    }
    return dataset, [], metadata


def _select_eval_cases(cases: list[BratsCase], case_count: int | str | None) -> list[BratsCase]:
    return cases[: _resolve_case_count(case_count, len(cases))]


def _resolve_case_count(case_count: int | str | None, available_count: int) -> int:
    if available_count <= 0:
        return 0
    if _is_all_case_count(case_count) or case_count is None:
        return available_count
    count = int(case_count)
    if count <= 0:
        raise ValueError("case_count must be a positive integer or 'all'.")
    return min(count, available_count)


def _is_all_case_count(case_count: int | str | None) -> bool:
    return isinstance(case_count, str) and case_count.strip().lower() == "all"


def _augment(image, label):
    if tf.random.uniform(()) > 0.5:
        image = tf.reverse(image, axis=[0])
        label = tf.reverse(label, axis=[0])
    if tf.random.uniform(()) > 0.5:
        image = tf.reverse(image, axis=[1])
        label = tf.reverse(label, axis=[1])
    return image, label
