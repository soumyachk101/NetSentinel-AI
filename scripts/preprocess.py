"""Data preprocessing utilities."""

import argparse
import logging
import pickle
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))

from training.data_prep import preprocess_dataset

logger = logging.getLogger(__name__)

# Map --dataset names to their expected raw input paths.
DATASET_INPUTS = {
    "synthetic": "data/raw/synthetic.csv",
    "CIC-IDS2017": "data/raw/CIC-IDS2017.csv",
    "CIC-IDS2018": "data/raw/CIC-IDS2018.csv",
    "UNSW-NB15": "data/raw/UNSW-NB15.csv",
    "CTU-13": "data/raw/CTU-13.csv",
}


def _unpack_split(split):
    """Handle DatasetSplit dataclass (or legacy 6/7-tuple)."""
    if isinstance(split, tuple):
        parts = list(split)
        while len(parts) < 7:
            parts.append(None)
        X_train, X_val, X_test, y_train, y_val, y_test, scaler = parts[:7]
        return X_train, X_val, X_test, y_train, y_val, y_test, scaler
    return (
        split.X_train,
        split.X_val,
        split.X_test,
        split.y_train,
        split.y_val,
        split.y_test,
        split.scaler,
    )


def _resolve_data_dir(input_path: str, output_dir: str) -> str:
    """Resolve the data_dir for preprocess_dataset from input_path.

    preprocess_dataset(data_dir) loads data_dir/features.csv. When
    input_path is a CSV file, stage it into output_dir/features.csv
    (if not already present) so the loader finds it.
    """
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    if input_path:
        src = Path(input_path)
        if src.is_dir():
            return str(src)
        if src.is_file():
            try:
                df = pd.read_csv(src)
                logger.info(f"Loaded {len(df)} records from {src}")
            except Exception as exc:
                logger.warning("Could not read %s (%s).", src, exc)
            staged = output / "features.csv"
            if not staged.exists():
                try:
                    shutil.copyfile(src, staged)
                    logger.info("Staged %s -> %s.", src, staged)
                except Exception as exc:
                    logger.warning("Could not stage input file (%s).", exc)
            return str(output)
    return str(output)


def preprocess_raw_data(input_path: str, output_dir: str):
    """Preprocess raw data and persist splits to output_dir."""
    data_dir = _resolve_data_dir(input_path, output_dir)
    split = preprocess_dataset(data_dir)
    X_train, X_val, X_test, y_train, y_val, y_test, scaler = _unpack_split(split)
    logger.info(
        f"Preprocessing complete: train={len(X_train)}, "
        f"val={len(X_val)}, test={len(X_test)}"
    )

    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "X_train.npy", np.asarray(X_train))
    np.save(out / "X_val.npy", np.asarray(X_val))
    np.save(out / "X_test.npy", np.asarray(X_test))
    np.save(out / "y_train.npy", np.asarray(y_train))
    np.save(out / "y_val.npy", np.asarray(y_val))
    np.save(out / "y_test.npy", np.asarray(y_test))
    if scaler is not None:
        with open(out / "scaler.pkl", "wb") as f:
            pickle.dump(scaler, f)
        logger.info("Saved scaler to %s.", out / "scaler.pkl")
    logger.info("Saved splits to %s (*.npy + scaler.pkl).", out)
    return X_train, X_val, X_test, y_train, y_val, y_test


def main(argv=None):
    parser = argparse.ArgumentParser(description="Preprocess raw network data.")
    parser.add_argument("--input", default=None, help="Path to raw CSV input.")
    parser.add_argument("--output-dir", default="data/processed")
    parser.add_argument(
        "--dataset",
        default=None,
        help="Dataset name; maps to a default input path.",
    )
    # Backward-compat positionals: preprocess.py [input_path [output_dir]]
    parser.add_argument("input_path", nargs="?", default=None)
    parser.add_argument("output_dir_pos", nargs="?", default=None)
    args = parser.parse_args(argv)

    input_path = args.input or args.input_path
    output_dir = args.output_dir
    if args.output_dir == "data/processed" and args.output_dir_pos:
        output_dir = args.output_dir_pos
    if args.dataset:
        mapped = DATASET_INPUTS.get(args.dataset)
        if mapped:
            if input_path is None and Path(mapped).exists():
                input_path = mapped
                logger.info("Dataset %s -> input %s.", args.dataset, mapped)
            elif input_path is None:
                logger.warning(
                    "Dataset %s maps to %s (not found); proceeding with %s.",
                    args.dataset,
                    mapped,
                    output_dir,
                )
            else:
                logger.info(
                    "Dataset %s noted; using explicit input %s.", args.dataset, input_path
                )
        else:
            logger.warning(
                "Unknown dataset '%s' (known: %s); using input %s.",
                args.dataset,
                sorted(DATASET_INPUTS),
                input_path,
            )

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )
    return preprocess_raw_data(input_path or output_dir, output_dir)


if __name__ == "__main__":
    main()
