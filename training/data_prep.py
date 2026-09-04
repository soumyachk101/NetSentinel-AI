"""Dataset preparation and preprocessing utilities."""

import logging
import os
from dataclasses import dataclass
from typing import Tuple

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

logger = logging.getLogger(__name__)


@dataclass
class DatasetSplit:
    """Container for dataset splits."""
    X_train: np.ndarray
    X_val: np.ndarray
    X_test: np.ndarray
    y_train: np.ndarray
    y_val: np.ndarray
    y_test: np.ndarray
    scaler: StandardScaler


def load_dataset(data_dir: str, filename: str = "features.csv") -> pd.DataFrame:
    """Load dataset from CSV file."""
    filepath = os.path.join(data_dir, filename)
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found: {filepath}")
    df = pd.read_csv(filepath)
    logger.info(f"Loaded {len(df)} samples from {filepath}")
    return df


def normalize_features(X_train, X_val, X_test):
    """Normalize features using StandardScaler."""
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    X_test_scaled = scaler.transform(X_test)
    return X_train_scaled, X_val_scaled, X_test_scaled, scaler


def preprocess_dataset(
    data_dir: str,
    test_size: float = 0.2,
    val_size: float = 0.1,
    random_state: int = 42,
) -> DatasetSplit:
    """Load, preprocess, and split dataset."""
    df = load_dataset(data_dir)

    # Separate features and target
    X = df.drop(columns=["label"] if "label" in df.columns else []).values
    y = df["label"].values if "label" in df.columns else np.zeros(len(df))

    # Split into train+val and test
    X_train_val, X_test, y_train_val, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y if len(np.unique(y)) > 1 else None
    )

    # Split train+val into train and val
    val_ratio = val_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_val, y_train_val, test_size=val_ratio, random_state=random_state,
        stratify=y_train_val if len(np.unique(y_train_val)) > 1 else None
    )

    # Normalize
    X_train, X_val, X_test, scaler = normalize_features(X_train, X_val, X_test)

    logger.info(f"Dataset split: train={len(X_train)}, val={len(X_val)}, test={len(X_test)}")
    return DatasetSplit(X_train, X_val, X_test, y_train, y_val, y_test, scaler)


def create_sequences(X: np.ndarray, seq_len: int) -> np.ndarray:
    """Create sliding window sequences for time-series models."""
    sequences = []
    for i in range(len(X) - seq_len + 1):
        sequences.append(X[i:i + seq_len])
    return np.array(sequences)
