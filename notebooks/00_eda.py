"""00 — Minimal EDA for NetSentinel AI sample flows.

Loads test_data/eda_sample.csv, falling back to data/processed/sample.csv,
then to synthetic data. Prints shape, label mix, and descriptives; writes
assets/eda_preview.png when matplotlib is available.
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = [ROOT / "test_data" / "eda_sample.csv", ROOT / "data" / "processed" / "sample.csv"]


def load_data() -> pd.DataFrame:
    for path in CANDIDATES:
        if path.exists():
            print(f"Loading {path}")
            return pd.read_csv(path)
    print("No fixture found — using synthetic fallback (seed=42).")
    rng = np.random.default_rng(42)
    return pd.DataFrame(
        {
            "flow_duration": rng.exponential(100, 1000),
            "total_fwd_packets": rng.integers(1, 100, 1000),
            "total_bwd_packets": rng.integers(1, 100, 1000),
            "label": rng.choice(["normal", "attack"], 1000, p=[0.8, 0.2]),
        }
    )


def main() -> None:
    df = load_data()
    print(f"shape: {df.shape}")
    print("columns:", list(df.columns))
    if "label" in df.columns:
        print("label mix:")
        print(df["label"].value_counts(normalize=True).round(3))
    print(df.describe(include="all").to_string())
    try:
        import matplotlib.pyplot as plt

        out = ROOT / "assets" / "eda_preview.png"
        numeric = df.select_dtypes(include="number").iloc[:, :4]
        numeric.hist(figsize=(10, 6), bins=30)
        plt.tight_layout()
        plt.savefig(out, dpi=100)
        print(f"wrote {out}")
    except ImportError:
        print("matplotlib not installed — skipping preview plot.")


if __name__ == "__main__":
    main()
