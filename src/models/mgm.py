from __future__ import annotations

from tensorflow.keras import layers

from models.blocks import conv_norm_act


def modality_enhancement_module(teacher, filters: int, name: str, reduction: int = 4):
    hidden_units = max(filters // reduction, 1)
    attention = layers.GlobalMaxPooling3D(name=f"{name}_gmp")(teacher)
    attention = layers.Dense(hidden_units, activation="relu", name=f"{name}_mlp_1")(attention)
    attention = layers.Dense(filters, activation="sigmoid", name=f"{name}_mlp_2")(attention)
    attention = layers.Reshape((1, 1, 1, filters), name=f"{name}_reshape")(attention)
    enhanced = layers.Multiply(name=f"{name}_scale")([teacher, attention])
    return layers.Add(name=f"{name}_out")([teacher, enhanced])


def modality_fusion_module(student, teacher, filters: int, name: str):
    fused = layers.Concatenate(axis=-1, name=f"{name}_concat")([student, teacher])
    guidance = conv_norm_act(fused, filters, kernel_size=1, name=f"{name}_guidance")
    return layers.Add(name=f"{name}_out")([student, guidance])


def modality_guidance_module(features: dict[str, object], filters: int, name: str):
    flair_teacher = modality_enhancement_module(features["Flair"], filters, name=f"{name}_flair_mem")
    t1c_teacher = modality_enhancement_module(features["T1c"], filters, name=f"{name}_t1c_mem")
    t2_student = modality_fusion_module(features["T2"], flair_teacher, filters, name=f"{name}_t2_mfm")
    t1_student = modality_fusion_module(features["T1"], t1c_teacher, filters, name=f"{name}_t1_mfm")
    return {
        "Flair": flair_teacher,
        "T2": t2_student,
        "T1": t1_student,
        "T1c": t1c_teacher,
    }
