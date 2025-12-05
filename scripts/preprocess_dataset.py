"""Preprocess the CICDDoS2019 (03-11) dataset for OTI-IoT IDS models.

Pipeline mirrors Section 4.4 (Step 5) of the reference paper:
1. Merge the CSV traces (Syn.csv, NetBIOS.csv, Portmap.csv, UDP.csv, UDPLag.csv).
2. Clean missing and duplicate rows.
3. Normalise features to [0, 1].
4. Label encode traffic classes: BENIGN=0, Portmap=1, NetBIOS=2, MSSQL=3, UDP=4, SYN=5.
5. Keep the 24 handcrafted features (configurable).
6. Balance classes via SMOTE (approximation of MLSMOTE for multi-class data).
7. Stratified train/val/test split with ratios 70/20/10.
8. Save processed CSVs and metadata JSON.

Usage:
    python scripts/preprocess_dataset.py --input data/raw --output data/processed \
        --features configs/features_03_11.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

CLASS_MAPPING = {
    "BENIGN": 0,
    "Portmap": 1,
    "NetBIOS": 2,
    "MSSQL": 3,
    "UDP": 4,
    "UDPLag": 4,
    "Syn": 5,
    "SYN": 5,  # guard against different casing
}

DEFAULT_FEATURES = [
    "Flow Duration",
    "Tot Fwd Pkts",
    "Tot Bwd Pkts",
    "TotLen Fwd Pkts",
    "TotLen Bwd Pkts",
    "Fwd Pkt Len Max",
    "Fwd Pkt Len Min",
    "Bwd Pkt Len Max",
    "Bwd Pkt Len Min",
    "Flow Byts/s",
    "Flow Pkts/s",
    "Flow IAT Mean",
    "Flow IAT Std",
    "Flow IAT Max",
    "Flow IAT Min",
    "Fwd IAT Tot",
    "Fwd IAT Mean",
    "Fwd IAT Max",
    "Fwd IAT Min",
    "Bwd IAT Tot",
    "Bwd IAT Mean",
    "Bwd IAT Max",
    "Bwd IAT Min",
    "Bwd Packets/s",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Preprocess CICDDoS2019 03-11 dataset")
    parser.add_argument("--input", type=Path, default=Path("data/raw"), help="Directory with raw CSV files")
    parser.add_argument("--output", type=Path, default=Path("data/processed"), help="Destination directory")
    parser.add_argument("--features", type=Path, default=None, help="Optional JSON file with feature list")
    parser.add_argument(
        "--test-size",
        type=float,
        default=0.1,
        help="Test split ratio (default 0.1). Validation ratio is derived from remaining set (default val 0.2).",
    )
    parser.add_argument(
        "--val-size",
        type=float,
        default=0.2,
        help="Validation split ratio from remaining data after test split (default 0.2).",
    )
    return parser.parse_args()


def load_feature_list(path: Path | None) -> list[str]:
    if path is None:
        return DEFAULT_FEATURES
    if not path.exists():
        raise FileNotFoundError(f"Feature file not found: {path}")
    with path.open() as handle:
        data = json.load(handle)
    if not isinstance(data, Iterable):
        raise ValueError("Feature file must contain a list")
    return list(data)


def ingest_dataset(input_dir: Path, feature_columns: list[str]) -> pd.DataFrame:
    """Load only required feature columns + label to conserve memory.

    The raw CSV files are large and contain 80+ columns. We stream them in
    chunks, keeping only the selected features and the `Label` column, and
    coerce everything to numeric where appropriate.
    """

    if not input_dir.exists():
        raise FileNotFoundError(f"Input directory does not exist: {input_dir}")
    csv_files = sorted(input_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {input_dir}. Place CICDDoS2019 subset files there.")

    required_columns = set(feature_columns) | {"Label"}
    frames: list[pd.DataFrame] = []

    for file in csv_files:
        header_columns = pd.read_csv(file, nrows=0, skipinitialspace=True).columns
        available_columns = list(required_columns.intersection(header_columns))
        missing_columns = required_columns.difference(available_columns)

        if "Label" not in available_columns:
            raise KeyError(f"Column 'Label' not present in file {file}")

        for chunk in pd.read_csv(
            file,
            usecols=available_columns,
            chunksize=100_000,
            low_memory=False,
            skipinitialspace=True,
        ):
            for col in feature_columns:
                if col not in chunk.columns:
                    chunk[col] = np.nan
                else:
                    chunk[col] = pd.to_numeric(chunk[col], errors="coerce", downcast="float")

            # ensure all required columns exist after processing
            for col in missing_columns:
                if col == "Label":
                    continue
                if col not in chunk.columns:
                    chunk[col] = np.nan

            ordered_cols = list(feature_columns) + ["Label"]
            chunk = chunk[ordered_cols]
            frames.append(chunk)

    combined = pd.concat(frames, ignore_index=True)
    return combined


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()
    df = df.drop_duplicates()
    return df


def select_features(df: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    missing = [feat for feat in features if feat not in df.columns]
    if missing:
        raise KeyError(
            "The following required features are missing from the dataset columns: " + ", ".join(missing)
        )
    return df[features]


def encode_labels(series: pd.Series) -> pd.Series:
    encoded = series.map(CLASS_MAPPING)
    if encoded.isnull().any():
        unknown = series[encoded.isnull()].unique().tolist()
        raise ValueError(f"Found labels without mapping: {unknown}. Update CLASS_MAPPING accordingly.")
    return encoded.astype(int)


def scale_features(train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    scaler = StandardScaler()
    scaler.fit(train)
    train_scaled = pd.DataFrame(scaler.transform(train), columns=train.columns)
    val_scaled = pd.DataFrame(scaler.transform(val), columns=val.columns)
    test_scaled = pd.DataFrame(scaler.transform(test), columns=test.columns)
    return train_scaled, val_scaled, test_scaled


def balance_dataset(features: pd.DataFrame, labels: pd.Series) -> tuple[pd.DataFrame, pd.Series]:
    smote = SMOTE(random_state=42)
    x_res, y_res = smote.fit_resample(features, labels)
    return pd.DataFrame(x_res, columns=features.columns), pd.Series(y_res, name=labels.name)


def save_splits(output_dir: Path, train_x: pd.DataFrame, train_y: pd.Series, val_x: pd.DataFrame, val_y: pd.Series, test_x: pd.DataFrame, test_y: pd.Series, metadata: dict) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    train = train_x.copy()
    train["label"] = train_y.values
    val = val_x.copy()
    val["label"] = val_y.values
    test = test_x.copy()
    test["label"] = test_y.values

    train.to_csv(output_dir / "train.csv", index=False)
    val.to_csv(output_dir / "val.csv", index=False)
    test.to_csv(output_dir / "test.csv", index=False)

    with (output_dir / "metadata.json").open("w") as handle:
        json.dump(metadata, handle, indent=2)


def main() -> None:
    args = parse_args()
    features = load_feature_list(args.features)

    combined = ingest_dataset(args.input, features)
    combined = clean_dataset(combined)

    known_labels = list(CLASS_MAPPING.keys())
    combined = combined[combined["Label"].isin(known_labels)]

    if "Label" not in combined.columns:
        raise KeyError("Expected 'Label' column not found in dataset. Check the raw CSV format.")

    feature_frame = select_features(combined, features)
    labels = encode_labels(combined["Label"])

    # initial train/test split (stratified)
    x_temp, x_test, y_temp, y_test = train_test_split(
        feature_frame,
        labels,
        test_size=args.test_size,
        random_state=42,
        stratify=labels,
    )

    # derive validation size relative to remaining data
    val_ratio_adjusted = args.val_size / (1 - args.test_size)
    x_train, x_val, y_train, y_val = train_test_split(
        x_temp,
        y_temp,
        test_size=val_ratio_adjusted,
        random_state=42,
        stratify=y_temp,
    )

    # balance only the training partition
    x_train_balanced, y_train_balanced = balance_dataset(x_train, y_train)

    # scale using training statistics
    x_train_scaled, x_val_scaled, x_test_scaled = scale_features(x_train_balanced, x_val, x_test)

    metadata = {
        "input_files": sorted([str(path) for path in args.input.glob("*.csv")]),
        "feature_count": len(features),
        "features": features,
        "class_mapping": CLASS_MAPPING,
        "splits": {
            "train": len(x_train_scaled),
            "val": len(x_val_scaled),
            "test": len(x_test_scaled),
        },
        "strategy": {
            "scaler": "MinMaxScaler",
            "balancing": "SMOTE",
            "random_state": 42,
        },
    }

    save_splits(args.output, x_train_scaled, y_train_balanced, x_val_scaled, y_val, x_test_scaled, y_test, metadata)
    print(f"Preprocessing complete. Files saved to {args.output}")


if __name__ == "__main__":
    main()
