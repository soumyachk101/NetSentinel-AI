"""Generate synthetic sample data for NetSentinel AI tests.

Writes CSV fixtures into ``test_data/`` (or ``--output-dir``):

- ``unsw_nb15_sample.csv`` — 1000 flows, UNSW-NB15-style labels
- ``ctu13_sample.csv`` — botnet-flavoured flows
- ``benign_traffic.csv`` — benign-only flows
- ``cicids2017_sample.csv`` / ``cicids2018_sample.csv`` — same shape with
  a differing ``dataset_source`` column
- ``edge_cases/empty.csv`` — header only, zero rows
- ``edge_cases/single_flow.csv`` — exactly one flow row
- ``edge_cases/malformed.csv`` — valid header plus corrupt rows

Flow columns mirror
``services.feature_extraction.flow_features.FlowFeatureExtractor.FEATURE_COLUMNS``
plus ``label`` and ``dataset_source``.

``generate_sample_flows()`` is kept unchanged for backward compatibility.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# Canonical flow columns (mirror FlowFeatureExtractor.FEATURE_COLUMNS).
FLOW_COLUMNS = [
    "src_ip", "dst_ip", "src_port", "dst_port", "protocol",
    "flow_duration",
    "total_fwd_packets", "total_bwd_packets",
    "total_fwd_bytes", "total_bwd_bytes",
    "flow_bytes_per_sec", "flow_packets_per_sec",
    "fwd_iat_mean", "fwd_iat_std", "fwd_iat_max", "fwd_iat_min",
    "bwd_iat_mean", "bwd_iat_std",
    "flag_syn_count", "flag_ack_count", "flag_fin_count",
    "flag_rst_count", "flag_psh_count", "flag_urg_count",
    "fwd_avg_bytes_per_pkt", "bwd_avg_bytes_per_pkt",
    "active_mean", "idle_mean",
    "port_scan_score",
    "mean_ttl", "mean_tcp_window", "payload_entropy",
]

UNSW_LABELS = [
    "BENIGN", "Fuzzers", "Analysis", "Backdoors", "DoS", "Exploits",
    "Generic", "Reconnaissance", "Shellcode", "Worms",
]
CTU_LABELS = ["BENIGN", "Botnet"]
CIC_LABELS = ["BENIGN", "DoS", "PortScan", "BruteForce", "WebAttack", "Infiltration"]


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


def _flow_frame(
    n_samples: int,
    labels: list,
    label_probs: list | None,
    dataset_source: str,
    seed: int,
    attack_boost: float = 0.0,
) -> pd.DataFrame:
    """Build a synthetic flow DataFrame with the canonical columns."""
    rng = np.random.default_rng(seed)
    n = n_samples
    src_ips = [f"192.168.1.{int(i) % 254 + 1}" for i in rng.integers(1, 255, n)]
    dst_ips = [f"10.0.0.{int(i) % 254 + 1}" for i in rng.integers(1, 255, n)]
    fwd_pkts = rng.integers(1, 1000, n)
    bwd_pkts = rng.integers(0, 500, n)
    fwd_bytes = rng.integers(64, 100000, n)
    bwd_bytes = rng.integers(0, 50000, n)
    duration = rng.uniform(0.1, 120.0, n)
    total_pkts = fwd_pkts + bwd_pkts
    total_bytes = fwd_bytes + bwd_bytes
    syn = rng.integers(0, 100, n)

    if label_probs is None:
        label_probs = [1.0 / len(labels)] * len(labels)
    chosen = rng.choice(labels, n, p=np.asarray(label_probs) / sum(label_probs))

    scan = np.clip(
        (syn / np.maximum(duration, 1e-6)) / 50.0 + attack_boost, 0.0, 1.0
    )
    df = pd.DataFrame({
        "src_ip": src_ips,
        "dst_ip": dst_ips,
        "src_port": rng.integers(1024, 65535, n),
        "dst_port": rng.integers(1, 65535, n),
        "protocol": rng.choice([6, 17], n),
        "flow_duration": duration,
        "total_fwd_packets": fwd_pkts,
        "total_bwd_packets": bwd_pkts,
        "total_fwd_bytes": fwd_bytes,
        "total_bwd_bytes": bwd_bytes,
        "flow_bytes_per_sec": total_bytes / np.maximum(duration, 1e-6),
        "flow_packets_per_sec": total_pkts / np.maximum(duration, 1e-6),
        "fwd_iat_mean": rng.uniform(0.001, 1.0, n),
        "fwd_iat_std": rng.uniform(0.001, 0.5, n),
        "fwd_iat_max": rng.uniform(0.01, 2.0, n),
        "fwd_iat_min": rng.uniform(0.001, 0.5, n),
        "bwd_iat_mean": rng.uniform(0.001, 1.0, n),
        "bwd_iat_std": rng.uniform(0.001, 0.5, n),
        "flag_syn_count": syn,
        "flag_ack_count": rng.integers(0, 500, n),
        "flag_fin_count": rng.integers(0, 50, n),
        "flag_rst_count": rng.integers(0, 10, n),
        "flag_psh_count": rng.integers(0, 100, n),
        "flag_urg_count": rng.integers(0, 5, n),
        "fwd_avg_bytes_per_pkt": fwd_bytes / np.maximum(fwd_pkts, 1),
        "bwd_avg_bytes_per_pkt": bwd_bytes / np.maximum(bwd_pkts, 1),
        "active_mean": rng.uniform(0.1, 10.0, n),
        "idle_mean": rng.uniform(0.1, 30.0, n),
        "port_scan_score": scan,
        "mean_ttl": rng.uniform(32, 128, n),
        "mean_tcp_window": rng.uniform(1024, 65535, n),
        "payload_entropy": rng.uniform(0.0, 8.0, n),
        "label": chosen,
        "dataset_source": [dataset_source] * n,
    })
    return df[[*FLOW_COLUMNS, "label", "dataset_source"]]


def generate_unsw_nb15_sample(output_dir: Path, n_samples: int = 1000) -> Path:
    probs = [0.6] + [0.4 / (len(UNSW_LABELS) - 1)] * (len(UNSW_LABELS) - 1)
    df = _flow_frame(n_samples, UNSW_LABELS, probs, "UNSW-NB15", seed=101)
    path = output_dir / "unsw_nb15_sample.csv"
    df.to_csv(path, index=False)
    logger.info("Wrote %d UNSW-NB15 rows -> %s", len(df), path)
    return path


def generate_ctu13_sample(output_dir: Path, n_samples: int = 1000) -> Path:
    df = _flow_frame(n_samples, CTU_LABELS, [0.7, 0.3], "CTU-13", seed=202)
    path = output_dir / "ctu13_sample.csv"
    df.to_csv(path, index=False)
    logger.info("Wrote %d CTU-13 rows -> %s", len(df), path)
    return path


def generate_benign_traffic(output_dir: Path, n_samples: int = 1000) -> Path:
    df = _flow_frame(n_samples, ["BENIGN"], [1.0], "BENIGN", seed=303)
    path = output_dir / "benign_traffic.csv"
    df.to_csv(path, index=False)
    logger.info("Wrote %d benign rows -> %s", len(df), path)
    return path


def generate_cicids_samples(output_dir: Path, n_samples: int = 1000) -> list:
    probs = [0.7] + [0.3 / (len(CIC_LABELS) - 1)] * (len(CIC_LABELS) - 1)
    paths = []
    for name, source, seed in (
        ("cicids2017_sample.csv", "CIC-IDS2017", 404),
        ("cicids2018_sample.csv", "CIC-IDS2018", 505),
    ):
        df = _flow_frame(n_samples, CIC_LABELS, probs, source, seed=seed)
        path = output_dir / name
        df.to_csv(path, index=False)
        logger.info("Wrote %d %s rows -> %s", len(df), source, path)
        paths.append(path)
    return paths


def generate_edge_cases(edge_dir: Path) -> list:
    """Write empty / single-flow / malformed CSV fixtures."""
    edge_dir.mkdir(parents=True, exist_ok=True)
    header = [*FLOW_COLUMNS, "label", "dataset_source"]

    empty_path = edge_dir / "empty.csv"
    pd.DataFrame(columns=header).to_csv(empty_path, index=False)

    single = _flow_frame(1, ["BENIGN"], [1.0], "EDGE", seed=606)
    single_path = edge_dir / "single_flow.csv"
    single.to_csv(single_path, index=False)

    malformed_path = edge_dir / "malformed.csv"
    good = _flow_frame(3, ["BENIGN"], [1.0], "EDGE", seed=707)
    good.to_csv(malformed_path, index=False)
    with open(malformed_path, "a") as fh:
        fh.write("10.0.0.1,missing_fields_only\n")
        fh.write("not_an_ip,also_bad,NaN,NaN,not_a_number\n")
        fh.write(",".join(["BAD"] * (len(header) + 4)) + "\n")
    logger.info("Wrote edge cases -> %s", edge_dir)
    return [empty_path, single_path, malformed_path]


def main(argv: list | None = None) -> Path:
    parser = argparse.ArgumentParser(description="Generate NetSentinel AI sample data.")
    parser.add_argument("--output-dir", default="test_data",
                        help="Directory for generated fixtures (default: test_data).")
    parser.add_argument("--n-samples", type=int, default=1000,
                        help="Rows per sample file (default: 1000).")
    args = parser.parse_args(argv)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    generate_unsw_nb15_sample(output_dir, args.n_samples)
    generate_ctu13_sample(output_dir, args.n_samples)
    generate_benign_traffic(output_dir, args.n_samples)
    generate_cicids_samples(output_dir, args.n_samples)
    generate_edge_cases(output_dir / "edge_cases")
    logger.info("Sample data generation complete -> %s", output_dir)
    return output_dir


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
