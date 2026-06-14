from __future__ import annotations

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

from models.blocks import ModalitySlice, decoder_level, downsample, encoder_level, upsample
from models.cmfm import cross_modal_fusion_module
from models.mgm import modality_guidance_module


def _channels(base_channels: int, num_levels: int) -> list[int]:
    return [base_channels * (2**idx) for idx in range(num_levels)]


def build_hts_net(
    patch_size=(32, 32, 32),
    num_classes: int = 4,
    base_channels: int = 4,
    num_levels: int = 4,
    modalities: list[str] | None = None,
    deep_supervision: bool = True,
) -> keras.Model:
    modalities = modalities or ["Flair", "T2", "T1", "T1c"]
    if modalities != ["Flair", "T2", "T1", "T1c"]:
        raise ValueError("This implementation expects modalities in order: Flair, T2, T1, T1c")

    min_dim = min(int(v) for v in patch_size)
    if min_dim // (2 ** (num_levels - 1)) < 2:
        raise ValueError("patch_size is too small for num_levels; reduce num_levels or increase patch_size")

    inputs = keras.Input(shape=tuple(patch_size) + (len(modalities),), name="image")
    split = {
        modality: ModalitySlice(i, name=f"split_{modality}")(inputs)
        for i, modality in enumerate(modalities)
    }

    filters_per_level = _channels(base_channels, num_levels)
    current = split
    skips: list[dict[str, object]] = []

    for level, filters in enumerate(filters_per_level):
        encoded = {
            modality: encoder_level(current[modality], filters, name=f"enc_l{level + 1}_{modality.lower()}")
            for modality in modalities
        }
        guided = modality_guidance_module(encoded, filters, name=f"mgm_l{level + 1}")
        skips.append(guided)
        if level < num_levels - 1:
            current = {
                modality: downsample(guided[modality], filters_per_level[level + 1], name=f"down_l{level + 1}_{modality.lower()}")
                for modality in modalities
            }

    x = cross_modal_fusion_module(skips[-1], filters_per_level[-1], name=f"cmfm_l{num_levels}")
    decoder_outputs = [(num_levels - 1, x)]

    for level in range(num_levels - 2, -1, -1):
        filters = filters_per_level[level]
        x = upsample(x, filters, name=f"dec_l{level + 1}")
        x = cross_modal_fusion_module(skips[level], filters, name=f"cmfm_l{level + 1}", up_feature=x)
        x = decoder_level(x, filters, name=f"dec_l{level + 1}_refine")
        decoder_outputs.append((level, x))

    logits = []
    selected_outputs = decoder_outputs if deep_supervision else [decoder_outputs[-1]]
    for level, feature in selected_outputs:
        head = layers.Conv3D(num_classes, 1, padding="same", name=f"seg_l{level + 1}")(feature)
        scale = 2**level
        if scale > 1:
            head = layers.UpSampling3D(size=(scale, scale, scale), name=f"seg_l{level + 1}_up")(head)
        logits.append(head)

    if len(logits) > 1:
        output = layers.Add(name="deep_supervision_sum")(logits)
    else:
        output = logits[0]
    output = layers.Activation("softmax", dtype="float32", name="segmentation")(output)
    return keras.Model(inputs=inputs, outputs=output, name="HTSNet")


def model_from_config(cfg: dict) -> keras.Model:
    return build_hts_net(
        patch_size=cfg.get("patch_size", [32, 32, 32]),
        num_classes=int(cfg.get("num_classes", 4)),
        base_channels=int(cfg.get("base_channels", 4)),
        num_levels=int(cfg.get("num_levels", 4)),
        modalities=list(cfg.get("modalities", ["Flair", "T2", "T1", "T1c"])),
        deep_supervision=bool(cfg.get("deep_supervision", True)),
    )


def custom_objects():
    from models.blocks import ChannelSlice, InstanceNormalization, ModalitySlice

    return {
        "ChannelSlice": ChannelSlice,
        "InstanceNormalization": InstanceNormalization,
        "ModalitySlice": ModalitySlice,
    }
