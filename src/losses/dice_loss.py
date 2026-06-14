from __future__ import annotations

import tensorflow as tf


def soft_dice_loss(y_true, y_pred, smooth: float = 1e-6):
    y_true = tf.cast(y_true, tf.float32)
    y_pred = tf.cast(y_pred, tf.float32)
    axes = tuple(range(1, len(y_pred.shape) - 1))
    numerator = 2.0 * tf.reduce_sum(y_true * y_pred, axis=axes)
    denominator = tf.reduce_sum(y_true + y_pred, axis=axes)
    dice = (numerator + smooth) / (denominator + smooth)
    return 1.0 - tf.reduce_mean(dice)


def dice_ce_loss(y_true, y_pred):
    dice = soft_dice_loss(y_true, y_pred)
    ce = tf.keras.losses.categorical_crossentropy(y_true, y_pred)
    return dice + tf.reduce_mean(ce)
