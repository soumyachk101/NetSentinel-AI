"""Benchmark script for model comparison."""

import time
import logging
import numpy as np
import torch
from models import LSTMDynamicsModel, TransformerDynamicsModel

logger = logging.getLogger(__name__)


def benchmark_inference(model, input_shape, num_runs=100):
    """Benchmark model inference time."""
    model.eval()
    x = torch.randn(*input_shape)

    # Warmup
    with torch.no_grad():
        for _ in range(10):
            _ = model(x)

    # Benchmark
    times = []
    with torch.no_grad():
        for _ in range(num_runs):
            start = time.time()
            _ = model(x)
            times.append(time.time() - start)

    return {
        "mean_ms": np.mean(times) * 1000,
        "std_ms": np.std(times) * 1000,
        "min_ms": np.min(times) * 1000,
        "max_ms": np.max(times) * 1000,
    }


def run_benchmarks():
    """Run all benchmarks."""
    logger.info("Running benchmarks...")

    lstm = LSTMDynamicsModel(input_dim=32)
    transformer = TransformerDynamicsModel(input_dim=32)

    lstm_results = benchmark_inference(lstm, (1, 10, 32))
    transformer_results = benchmark_inference(transformer, (1, 10, 32))

    logger.info("LSTM Results:")
    for k, v in lstm_results.items():
        logger.info(f" {k}: {v:.2f}")

    logger.info("Transformer Results:")
    for k, v in transformer_results.items():
        logger.info(f" {k}: {v:.2f}")


if __name__ == "__main__":
    run_benchmarks()
