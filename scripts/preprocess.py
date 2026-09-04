"""Data preprocessing utilities."""

import logging
import pandas as pd
from training.data_prep import preprocess_dataset

logger = logging.getLogger(__name__)


def preprocess_raw_data(input_path: str, output_dir: str):
    df = pd.read_csv(input_path)
    logger.info(f"Preprocessing {len(df)} records")
    X_train, X_val, X_test, y_train, y_val, y_test = preprocess_dataset(output_dir)
    logger.info("Preprocessing complete")
    return X_train, X_val, X_test, y_train, y_val, y_test
