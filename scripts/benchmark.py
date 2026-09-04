"""Benchmark script for model comparison."""

import argparse
import json
import logging
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.append(str(Path(__file__).resolve().parent.parent))

try:
    from services.world_model.lstm_model import LSTMDynamicsModel
except ImportError:  # pragma: no cover - legacy fallback
    from models.world_models import LSTMDynamicsModel  # type: ignore

try:
    from services.world_model.transformer_model import (
        TemporalTransformerModel as TransformerDynamicsModel,
    )
except ImportError:  # pragma: no cover - legacy fallback
    from models.world_models import TransformerDynamicsModel  # type: ignore

try:
    from services.world_model.gnn_model import GNNDynamicsModel
except Exception:  # pragma: no cover - optional dependency
    GNNDynamicsModel = None  # type: ignore

logger = logging.getLogger(__name__)

DEFAULT_REPORT = str(Path(__file__).resolve().parent / "benchmark_report.json")


def benchmark_inference(model, input_shape, num_runs=100):
    """Benchmark model inference time."""
    model.eval()
    x = torch.randn(*input_shape)

    # Warmup
    with torch.no_grad():
        for _ in range(10):
            out = model(x)
            if isinstance(out, tuple):
                out = out[0]

    # Benchmark
    times = []
    with torch.no_grad():
        for _ in range(num_runs):
            start = time.time()
            out = model(x)
            if isinstance(out, tuple):
                out = out[0]
            if x.is_cuda:
                torch.cuda.synchronize()
            times.append(time.time() - start)

    mean_s = float(np.mean(times))
    batch = int(input_shape[0])
    return {
        "mean_ms": mean_s * 1000,
        "std_ms": float(np.std(times)) * 1000,
        "min_ms": float(np.min(times)) * 1000,
        "max_ms": float(np.max(times)) * 1000,
        "flows_per_sec": float(batch / mean_s) if mean_s > 0 else 0.0,
        "batch_size": batch,
        "num_runs": int(num_runs),
    }


def _benchmark_gnn(input_dim: int, num_runs: int):
    """Benchmark GNN if available; returns (results, note)."""
    if GNNDynamicsModel is None:
        return None, "torch_geometric/GNN unavailable"
    try:
        from torch_geometric.data import Data

        model = GNNDynamicsModel(node_dim=input_dim)
        model.eval()
        n_nodes = 8
        x = torch.randn(n_nodes, input_dim)
        row = torch.arange(n_nodes - 1)
        col = torch.arange(1, n_nodes)
        edge_index = torch.stack(
            [torch.cat([row, col]), torch.cat([col, row])]
        ).contiguous()
        edge_attr = torch.ones((edge_index.size(1), 8))
        batch = torch.zeros(n_nodes, dtype=torch.long)
        data = Data(x=x, edge_index=edge_index, edge_attr=edge_attr, batch=batch)
        with torch.no_grad():
            for _ in range(10):
                _ = model(data)
        times = []
        with torch.no_grad():
            for _ in range(num_runs):
                start = time.time()
                _ = model(data)
                times.append(time.time() - start)
        mean_s = float(np.mean(times))
        return {
            "mean_ms": mean_s * 1000,
            "std_ms": float(np.std(times)) * 1000,
            "min_ms": float(np.min(times)) * 1000,
            "max_ms": float(np.max(times)) * 1000,
            "flows_per_sec": float(1.0 / mean_s) if mean_s > 0 else 0.0,
            "batch_size": 1,
            "num_runs": int(num_runs),
            "nodes": n_nodes,
        }, None
    except Exception as exc:
        return None, f"gnn benchmark failed: {exc}"


def run_benchmarks(input_dim=32, seq_len=10, num_runs=100, output=None):
    """Run all benchmarks."""
    logger.info("Running benchmarks...")

    try:
        lstm = LSTMDynamicsModel(state_dim=input_dim)
    except TypeError:
        lstm = LSTMDynamicsModel(input_dim=input_dim)
    try:
        transformer = TransformerDynamicsModel(state_dim=input_dim)
    except TypeError:
        transformer = TransformerDynamicsModel(input_dim=input_dim)

    seq_shape = (1, seq_len, input_dim)
    lstm_results = benchmark_inference(lstm, seq_shape, num_runs=num_runs)
    transformer_results = benchmark_inference(transformer, seq_shape, num_runs=num_runs)

    logger.info("LSTM Results:")
    for k, v in lstm_results.items():
        logger.info(f" {k}: {v:.2f}" if isinstance(v, float) else f" {k}: {v}")
    logger.info(f" LSTM throughput: {lstm_results['flows_per_sec']:.1f} flows/sec")

    logger.info("Transformer Results:")
    for k, v in transformer_results.items():
        logger.info(f" {k}: {v:.2f}" if isinstance(v, float) else f" {k}: {v}")
    logger.info(
        f" Transformer throughput: {transformer_results['flows_per_sec']:.1f} flows/sec"
    )

    report = {
        "input_dim": input_dim,
        "seq_len": seq_len,
        "num_runs": num_runs,
        "models": {
            "lstm": lstm_results,
            "transformer": transformer_results,
        },
    }

    gnn_results, gnn_note = _benchmark_gnn(input_dim, num_runs)
    if gnn_results is not None:
        logger.info("GNN Results:")
        for k, v in gnn_results.items():
            logger.info(f" {k}: {v:.2f}" if isinstance(v, float) else f" {k}: {v}")
        logger.info(f" GNN throughput: {gnn_results['flows_per_sec']:.1f} flows/sec")
        report["models"]["gnn"] = gnn_results
    else:
        logger.warning("Skipping GNN benchmark (%s).", gnn_note)
        report["models"]["gnn"] = {"skipped": gnn_note}

    # Latency comparison summary.
    means = {
        name: vals.get("mean_ms")
        for name, vals in report["models"].items()
        if isinstance(vals.get("mean_ms"), (int, float))
    }
    if means:
        fastest = min(means, key=means.get)  # type: ignore
        report["fastest_mean_ms"] = {"model": fastest, "mean_ms": means[fastest]}

    output_path = Path(output or DEFAULT_REPORT)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2))
    logger.info("Wrote benchmark report to %s.", output_path)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Benchmark world-model inference.")
    parser.add_argument("--input-dim", type=int, default=32)
    parser.add_argument("--seq-len", type=int, default=10)
    parser.add_argument("--num-runs", type=int, default=100)
    parser.add_argument("--output", default=DEFAULT_REPORT)
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
    )
    return run_benchmarks(
        input_dim=args.input_dim,
        seq_len=args.seq_len,
        num_runs=args.num_runs,
        output=args.output,
    )


if __name__ == "__main__":
    main()
