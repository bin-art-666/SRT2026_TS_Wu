from __future__ import annotations

from tensorflow.keras import layers

from models.blocks import ChannelSlice, conv_norm_act


def _project_feature(feature, filters: int, name: str):
    return conv_norm_act(feature, filters, kernel_size=1, name=f"{name}_proj")


def cross_modal_fusion_module(
    modality_features: dict[str, object],
    filters: int,
    name: str,
    up_feature=None,
):
    features = [
        _project_feature(modality_features[key], filters, name=f"{name}_{key.lower()}")
        for key in ("Flair", "T2", "T1", "T1c")
    ]
    if up_feature is not None:
        features.append(_project_feature(up_feature, filters, name=f"{name}_up"))

    context = layers.Concatenate(axis=-1, name=f"{name}_context_concat")(features)
    context = conv_norm_act(context, filters, kernel_size=1, name=f"{name}_context")

    score_maps = []
    for index, feature in enumerate(features):
        score_input = layers.Concatenate(axis=-1, name=f"{name}_score_{index + 1}_concat")([feature, context])
        score_maps.append(layers.Conv3D(1, 1, padding="same", name=f"{name}_score_{index + 1}")(score_input))

    scores = layers.Concatenate(axis=-1, name=f"{name}_scores")(score_maps)
    weights = layers.Softmax(axis=-1, name=f"{name}_softmax_weights")(scores)
    weighted_features = []
    for index, feature in enumerate(features):
        weight = ChannelSlice(index, name=f"{name}_weight_{index + 1}")(weights)
        weighted_features.append(layers.Multiply(name=f"{name}_weighted_{index + 1}")([feature, weight]))

    fused = layers.Concatenate(axis=-1, name=f"{name}_fused_concat")(weighted_features)
    return conv_norm_act(fused, filters, kernel_size=1, name=f"{name}_out")
