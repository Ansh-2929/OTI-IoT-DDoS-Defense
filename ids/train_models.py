"""Train deep-learning IDS models for OTI-IoT.

This script expects preprocessed CSV splits (train.csv, val.csv, test.csv)
from `scripts/preprocess_dataset.py`. It trains multiple architectures
(GRU, LSTM, Bi-LSTM, Bi-GRU, stacked GRUs) and stores weights + metrics.

Usage:
    python ids/train_models.py --data-dir data/processed --model gru
    python ids/train_models.py --data-dir data/processed --model all
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.callbacks import EarlyStopping
# Import new layers for the hybrid model
from tensorflow.keras.layers import (
    Conv1D,
    MaxPooling1D,
    BatchNormalization,
    Dropout,
    Dense,
    GRU,
    LSTM,
    Bidirectional,
)
from sklearn.metrics import classification_report, confusion_matrix

MODEL_CHOICES = [
    "gru",
    "lstm",
    "bi_lstm",
    "bi_gru",
    "stacked_gru2",
    "stacked_gru3",
    "cnn_gru",  # <-- NEW HYBRID MODEL
]

LABEL_NAMES = ["BENIGN", "Portmap", "NetBIOS", "MSSQL", "UDP", "SYN"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train IDS models for OTI-IoT")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/processed"),
        help="Directory with train/val/test CSVs",
    )
    parser.add_argument(
        "--model",
        choices=MODEL_CHOICES + ["all"],
        default="all",
        help="Model architecture to train",
    )
    parser.add_argument(
        "--epochs", type=int, default=40, help="Training epochs (paper used 40)"
    )
    parser.add_argument(
        "--batch-size", type=int, default=1000, help="Batch size (paper used 1000)"
    )
    parser.add_argument(
        "--learning-rate", type=float, default=1e-3, help="Learning rate"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("ids/models"),
        help="Folder for saved weights and metrics",
    )
    return parser.parse_args()


def load_split(data_dir: Path, name: str) -> tuple[np.ndarray, np.ndarray]:
    path = data_dir / f"{name}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Expected split not found: {path}")
    df = pd.read_csv(path)
    if "label" not in df.columns:
        raise KeyError(f"File {path} missing 'label' column")
    x = df.drop(columns=["label"]).to_numpy(dtype=np.float32)
    y = tf.keras.utils.to_categorical(
        df["label"].to_numpy(dtype=int), num_classes=len(LABEL_NAMES)
    )
    return x, y


def build_model(
    input_shape: tuple[int, ...], name: str, learning_rate: float
) -> tf.keras.Model:
    model = tf.keras.Sequential(name=name)
    if name == "gru":
        model.add(GRU(128, input_shape=input_shape))
    elif name == "lstm":
        model.add(LSTM(128, input_shape=input_shape))
    elif name == "bi_lstm":
        model.add(Bidirectional(LSTM(128), input_shape=input_shape))
    elif name == "bi_gru":
        model.add(Bidirectional(GRU(128), input_shape=input_shape))
    elif name == "stacked_gru2":
        model.add(GRU(128, return_sequences=True, input_shape=input_shape))
        model.add(GRU(64))
    elif name == "stacked_gru3":
        model.add(GRU(128, return_sequences=True, input_shape=input_shape))
        model.add(GRU(64, return_sequences=True))
        model.add(GRU(32))
    
    # --- NEW HYBRID MODEL ARCHITECTURE ---
    elif name == "cnn_gru":
        # We treat the 24 features as a "sequence" for the CNN
        # input_shape will be (24, 1)
        model.add(Conv1D(64, kernel_size=3, activation="relu", input_shape=input_shape, padding="same"))
        model.add(BatchNormalization())
        model.add(MaxPooling1D(pool_size=2))
        model.add(GRU(128)) # The GRU layer processes the output of the CNN
    # --- END OF NEW MODEL ---
    
    else:
        raise ValueError(f"Unknown model name: {name}")

    model.add(Dense(64, activation="relu"))
    model.add(Dropout(0.3))
    model.add(Dense(len(LABEL_NAMES), activation="softmax"))

    optimizer = tf.keras.optimizers.Adam(learning_rate=learning_rate)
    model.compile(
        optimizer=optimizer,
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def train_and_evaluate(
    name: str,
    train_x: np.ndarray,
    train_y: np.ndarray,
    val_x: np.ndarray,
    val_y: np.ndarray,
    test_x: np.ndarray,
    test_y: np.ndarray,
    epochs: int,
    batch_size: int,
    learning_rate: float,
    output_dir: Path,
) -> None:
    
    # --- NEW DATA SHAPE FOR CNN ---
    if name == "cnn_gru":
        # CNNs work best on (batch, steps, features)
        # We'll treat the 24 features as 24 "steps" of 1 feature
        train_x_3d = np.expand_dims(train_x, axis=2) # Shape: (samples, 24, 1)
        val_x_3d = np.expand_dims(val_x, axis=2)
        test_x_3d = np.expand_dims(test_x, axis=2)
        input_shape = (train_x_3d.shape[1], train_x_3d.shape[2]) # (24, 1)
    else:
        # Original shape for RNNs: (batch, timesteps, features)
        # We treat each 24-feature vector as 1 "timestep"
        train_x_3d = np.expand_dims(train_x, axis=1) # Shape: (samples, 1, 24)
        val_x_3d = np.expand_dims(val_x, axis=1)
        test_x_3d = np.expand_dims(test_x, axis=1)
        input_shape = (train_x_3d.shape[1], train_x_3d.shape[2]) # (1, 24)
    # --- END OF SHAPE CHANGE ---

    model = build_model(input_shape, name, learning_rate)
    
    # We set it to monitor the validation accuracy and stop if it doesn't improve for 5 epochs
    early_stopper = EarlyStopping(monitor='val_accuracy', patience=5, restore_best_weights=True)
    
    history = model.fit(
        train_x_3d,
        train_y,
        validation_data=(val_x_3d, val_y),
        epochs=epochs,
        batch_size=batch_size,
        verbose=2,
        callbacks=[early_stopper]
    )

    test_predictions = model.predict(test_x_3d)
    y_true = np.argmax(test_y, axis=1)
    y_pred = np.argmax(test_predictions, axis=1)

    report = classification_report(
        y_true, y_pred, target_names=LABEL_NAMES, output_dict=True
    )
    cm = confusion_matrix(y_true, y_pred).tolist()

    output_dir.mkdir(parents=True, exist_ok=True)
    model.save(output_dir / f"{name}.keras")

    metrics = {
        "history": {
            key: [float(v) for v in values] for key, values in history.history.items()
        },
        "classification_report": report,
        "confusion_matrix": cm,
    }
    with (output_dir / f"{name}_metrics.json").open("w") as handle:
        json.dump(metrics, handle, indent=2)

    print(f"Model {name} trained. Results saved to {output_dir}")


def main() -> None:
    args = parse_args()

    train_x, train_y = load_split(args.data_dir, "train")
    val_x, val_y = load_split(args.data_dir, "val")
    test_x, test_y = load_split(args.data_dir, "test")

    models_to_run = MODEL_CHOICES if args.model == "all" else [args.model]

    for model_name in models_to_run:
        train_and_evaluate(
            model_name,
            train_x,
            train_y,
            val_x,
            val_y,
            test_x,
            test_y,
            epochs=args.epochs,
            batch_size=args.batch_size,
            learning_rate=args.learning_rate,
            output_dir=args.output_dir,
        )


if __name__ == "__main__":
    main()