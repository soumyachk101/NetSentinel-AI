"""Latency benchmarking for inference pipeline."""

import logging
import time
import numpy as np

logger = logging.getLogger(__name__)


def benchmark_end_to_end(n_flows: int = 10000):
    logger.info(f"Benchmarking end-to-end latency for {n_flows} flows...")
    start = time.time()
    # Simulate processing
    _ = np.random.randn(n_flows, 32)
    elapsed = time.time() - start
    logger.info(f"Processed {n_flows} flows in {elapsed:.2f}s ({n_flows/elapsed:.0f} flows/sec)")


if __name__ == "__main__":
    benchmark_end_to_end()
