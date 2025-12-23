import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from typing import Tuple


class LSTMModel:
    def __init__(self, sequence_length: int = 10, image_size: Tuple[int, int] = (224, 224)):
        self.sequence_length = sequence_length
        self.image_size = (224, 224)   # force consistent resolution
        self.model = None
        self.history = None

    def build_model(self, use_lightweight: bool = False) -> models.Model:
        """
        Build LSTM + CNN hybrid network.
        Automatically resizes all frames to 224x224 (fix shape mismatch).
        """

        # FIXED SHAPE (No mismatch errors)
        inputs = layers.Input(shape=(self.sequence_length, None, None, 1))

        # FORCE resize to 224x224 for safety
        x = layers.TimeDistributed(layers.Resizing(224, 224))(inputs)

        if use_lightweight:
            # -------- LIGHT MODEL -------- #
            x = layers.TimeDistributed(layers.Conv2D(16, (3, 3), activation='relu', padding='same'))(x)
            x = layers.TimeDistributed(layers.MaxPooling2D((2, 2)))(x)

            x = layers.TimeDistributed(layers.Conv2D(32, (3, 3), activation='relu', padding='same'))(x)
            x = layers.TimeDistributed(layers.MaxPooling2D((2, 2)))(x)

            x = layers.TimeDistributed(layers.Conv2D(64, (3, 3), activation='relu', padding='same'))(x)
            x = layers.TimeDistributed(layers.MaxPooling2D((2, 2)))(x)

            # Memory-efficient
            x = layers.TimeDistributed(layers.GlobalAveragePooling2D())(x)

            x = layers.LSTM(128, return_sequences=True, dropout=0.2)(x)
            x = layers.LSTM(64, dropout=0.2)(x)

        else:
            # -------- HEAVY MODEL -------- #
            x = layers.TimeDistributed(layers.Conv2D(32, (3, 3), activation='relu', padding='same'))(x)
            x = layers.TimeDistributed(layers.BatchNormalization())(x)
            x = layers.TimeDistributed(layers.MaxPooling2D((2, 2)))(x)

            x = layers.TimeDistributed(layers.Conv2D(64, (3, 3), activation='relu', padding='same'))(x)
            x = layers.TimeDistributed(layers.BatchNormalization())(x)
            x = layers.TimeDistributed(layers.MaxPooling2D((2, 2)))(x)

            x = layers.TimeDistributed(layers.Conv2D(128, (3, 3), activation='relu', padding='same'))(x)
            x = layers.TimeDistributed(layers.BatchNormalization())(x)
            x = layers.TimeDistributed(layers.MaxPooling2D((2, 2)))(x)

            x = layers.TimeDistributed(layers.Flatten())(x)

            x = layers.LSTM(256, return_sequences=True, dropout=0.2)(x)
            x = layers.LSTM(128, dropout=0.2)(x)

        # -------- Dense layers -------- #
        x = layers.Dense(128, activation='relu')(x)
        x = layers.BatchNormalization()(x)
        x = layers.Dropout(0.3)(x)

        x = layers.Dense(64, activation='relu')(x)
        x = layers.Dropout(0.2)(x)

        outputs = layers.Dense(1, activation='sigmoid')(x)

        self.model = models.Model(inputs=inputs, outputs=outputs)
        return self.model

    def compile_model(self):
        if self.model is None:
            raise ValueError("Model not built yet.")

        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss="binary_crossentropy",
            metrics=[
                keras.metrics.Accuracy(),
                keras.metrics.Precision(),
                keras.metrics.Recall(),
                keras.metrics.AUC()
            ]
        )

    def train(self, x_train, y_train, x_val, y_val, epochs=50, batch_size=16):
        if self.model is None:
            raise ValueError("Model not built yet.")

        callbacks = [
            keras.callbacks.EarlyStopping(monitor="val_loss", patience=5, restore_best_weights=True),
            keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, min_lr=1e-5)
        ]

        self.history = self.model.fit(
            x_train, y_train,
            validation_data=(x_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        return self.history.history

    def evaluate(self, x_test, y_test):
        if self.model is None:
            raise ValueError("Model not built yet.")

        results = self.model.evaluate(x_test, y_test, verbose=0)
        return {
            "loss": float(results[0]),
            "accuracy": float(results[1]),
            "precision": float(results[2]),
            "recall": float(results[3]),
            "auc": float(results[4])
        }

    def predict(self, x):
        if self.model is None:
            raise ValueError("Model not built yet.")

        p = self.model.predict(x)
        return (p > 0.5).astype(int).flatten(), p.flatten()

    def save_model(self, filepath):
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        self.model.save(filepath)

    def load_model(self, filepath):
        self.model = keras.models.load_model(filepath)

    def get_model_summary(self):
        if self.model is None:
            return "Model not built yet"

        lines = []
        self.model.summary(print_fn=lambda x: lines.append(x))
        return "\n".join(lines)
