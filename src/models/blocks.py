from __future__ import annotations

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers


@tf.keras.utils.register_keras_serializable(package="srt")
class InstanceNormalization(layers.Layer):
    def __init__(self, epsilon: float = 1e-5, **kwargs):
        super().__init__(**kwargs)
        self.epsilon = epsilon

    def build(self, input_shape):
        channels = input_shape[-1]
        self.gamma = self.add_weight(
            name="gamma",
            shape=(channels,),
            initializer="ones",
            trainable=True,
        )
        self.beta = self.add_weight(
            name="beta",
            shape=(channels,),
            initializer="zeros",
            trainable=True,
        )
        super().build(input_shape)

    def call(self, inputs):
        mean, variance = tf.nn.moments(inputs, axes=[1, 2, 3], keepdims=True)
        normalized = (inputs - mean) / tf.sqrt(variance + self.epsilon)
        return normalized * self.gamma + self.beta

    def get_config(self):
        config = super().get_config()
        config.update({"epsilon": self.epsilon})
        return config


@tf.keras.utils.register_keras_serializable(package="srt")
class ModalitySlice(layers.Layer):
    def __init__(self, index: int, **kwargs):
        super().__init__(**kwargs)
        self.index = int(index)

    def call(self, inputs):
        return inputs[..., self.index : self.index + 1]

    def get_config(self):
        config = super().get_config()
        config.update({"index": self.index})
        return config


@tf.keras.utils.register_keras_serializable(package="srt")
class ChannelSlice(layers.Layer):
    def __init__(self, index: int, **kwargs):
        super().__init__(**kwargs)
        self.index = int(index)

    def call(self, inputs):
        return inputs[..., self.index : self.index + 1]

    def get_config(self):
        config = super().get_config()
        config.update({"index": self.index})
        return config


def instance_norm(x, name: str | None = None):
    return InstanceNormalization(name=name)(x)


def conv_norm_act(
    x,
    filters: int,
    kernel_size: int = 3,
    strides: int = 1,
    dilation_rate: int = 1,
    name: str | None = None,
):
    prefix = f"{name}_" if name else ""
    x = layers.Conv3D(
        filters,
        kernel_size,
        strides=strides,
        dilation_rate=dilation_rate,
        padding="same",
        use_bias=False,
        name=f"{prefix}conv",
    )(x)
    x = instance_norm(x, name=f"{prefix}in")
    return layers.LeakyReLU(negative_slope=0.01, name=f"{prefix}lrelu")(x)


def residual_dilated_block(x, filters: int, name: str):
    shortcut = x
    x = conv_norm_act(x, filters, dilation_rate=2, name=f"{name}_dilated1")
    x = layers.Conv3D(filters, 3, padding="same", use_bias=False, dilation_rate=2, name=f"{name}_dilated2_conv")(x)
    x = instance_norm(x, name=f"{name}_dilated2_in")
    if shortcut.shape[-1] != filters:
        shortcut = layers.Conv3D(filters, 1, padding="same", use_bias=False, name=f"{name}_shortcut")(shortcut)
    x = layers.Add(name=f"{name}_add")([shortcut, x])
    return layers.LeakyReLU(negative_slope=0.01, name=f"{name}_out")(x)


def encoder_level(x, filters: int, name: str):
    x = conv_norm_act(x, filters, name=f"{name}_conv1")
    x = conv_norm_act(x, filters, name=f"{name}_conv2")
    return residual_dilated_block(x, filters, name=f"{name}_res")


def decoder_level(x, filters: int, name: str):
    x = conv_norm_act(x, filters, name=f"{name}_conv1")
    x = residual_dilated_block(x, filters, name=f"{name}_res")
    return x


def downsample(x, filters: int, name: str):
    return conv_norm_act(x, filters, strides=2, name=name)


def upsample(x, filters: int, name: str):
    x = layers.UpSampling3D(size=(2, 2, 2), name=f"{name}_up")(x)
    return conv_norm_act(x, filters, kernel_size=1, name=f"{name}_proj")
