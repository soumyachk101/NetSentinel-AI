"""Generate sample data for testing."""

import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def generate_sample_flows(n_samples: int = 1000, output_path: str = "data/processed/sample.csv"):
    np.random.seed(42)
    data = {
        "flow_duration": np.random.exponential(100, n_samples),
        "total_fwd_packets": np.random.randint(1, 100, n_samples),
        "total_bwd_packets": np.random.randint(1, 100, n_samples),
        "total_fwd_bytes": np.random.randint(64, 10000, n_samples),
        "total_bwd_bytes": np.random.randint(64, 10000, n_samples),
        "label": np.random.choice(["normal", "attack"], n_samples, p=[0.8, 0.2]),
    }
    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)
    logger.info(f"Generated {n_samples} samples -> {output_path}")
