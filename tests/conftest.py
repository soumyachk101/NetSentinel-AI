"""
Pytest configuration and shared fixtures for NetSentinel AI test suite.
"""
import os
import sys
import uuid
import struct
import numpy as np
import pandas as pd
from pathlib import Path
from unittest.mock import MagicMock, patch
from datetime import datetime

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test_netsentinel")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/1")
os.environ.setdefault("MODEL_PATH", "models/lstm_dynamics.pt")
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("DEBUG", "true")


def pytest_configure(config):
    """Register custom markers (pyproject uses --strict-markers)."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (model forward passes, e2e)."
    )


@pytest.fixture
def sample_flows_df():
 np.random.seed(42)
 n_flows = 100
 return pd.DataFrame({
 "flow_id": [str(uuid.uuid4()) for _ in range(n_flows)],
 "timestamp": pd.date_range("2024-01-01", periods=n_flows, freq="1min"),
 "time_window": [60] * n_flows,
 "src_ip": ["192.168.1.{}".format(i % 254 + 1) for i in range(n_flows)],
 "dst_ip": ["10.0.0.{}".format(i % 254 + 1) for i in range(n_flows)],
 "src_port": np.random.randint(1024, 65535, n_flows),
 "dst_port": np.random.randint(1, 65535, n_flows),
 "protocol": np.random.choice([6, 17], n_flows),
 "flow_duration": np.random.uniform(0.1, 120.0, n_flows),
 "total_fwd_packets": np.random.randint(1, 1000, n_flows),
 "total_bwd_packets": np.random.randint(0, 500, n_flows),
 "total_fwd_bytes": np.random.randint(64, 100000, n_flows),
 "total_bwd_bytes": np.random.randint(0, 50000, n_flows),
 "flow_bytes_per_sec": np.random.uniform(100, 10000, n_flows),
 "flow_packets_per_sec": np.random.uniform(1, 1000, n_flows),
 "fwd_iat_mean": np.random.uniform(0.001, 1.0, n_flows),
 "fwd_iat_std": np.random.uniform(0.001, 0.5, n_flows),
 "fwd_iat_max": np.random.uniform(0.01, 2.0, n_flows),
 "fwd_iat_min": np.random.uniform(0.001, 0.5, n_flows),
 "bwd_iat_mean": np.random.uniform(0.001, 1.0, n_flows),
 "bwd_iat_std": np.random.uniform(0.001, 0.5, n_flows),
 "flag_syn_count": np.random.randint(0, 100, n_flows),
 "flag_ack_count": np.random.randint(0, 500, n_flows),
 "flag_fin_count": np.random.randint(0, 50, n_flows),
 "flag_rst_count": np.random.randint(0, 10, n_flows),
 "flag_psh_count": np.random.randint(0, 100, n_flows),
 "flag_urg_count": np.random.randint(0, 5, n_flows),
 "active_mean": np.random.uniform(0.1, 10.0, n_flows),
 "idle_mean": np.random.uniform(0.1, 30.0, n_flows),
 "fwd_avg_bytes_per_pkt": np.random.uniform(64, 1500, n_flows),
 "bwd_avg_bytes_per_pkt": np.random.uniform(64, 1500, n_flows),
 "label": np.random.choice(["BENIGN", "DoS", "PortScan"], n_flows, p=[0.7, 0.15, 0.15]),
 "dataset_source": ["CIC-IDS2017"] * n_flows,
 })


@pytest.fixture
def sample_state_vectors():
 np.random.seed(44)
 return np.random.randn(50, 10, 32).astype(np.float32)


@pytest.fixture
def sample_single_state_vector():
 np.random.seed(45)
 return np.random.randn(32).astype(np.float32)


@pytest.fixture
def sample_session(tmp_path):
 session_id = str(uuid.uuid4())
 session_dir = tmp_path / "uploads" / session_id
 session_dir.mkdir(parents=True)
 return {
 "session_id": session_id,
 "filename": "test_traffic.pcap",
 "file_size_bytes": 1024 * 1024,
 "status": "processing",
 "created_at": datetime.utcnow().isoformat(),
 "upload_path": str(session_dir / "test_traffic.pcap"),
 "features_path": str(session_dir / "features.parquet"),
 "results_path": str(session_dir / "results.json"),
 }


@pytest.fixture
def mock_api_client():
 """Provide a FastAPI TestClient if available."""
 try:
  from fastapi.testclient import TestClient
  from api.main import app
  return TestClient(app)
 except Exception:
  return None


PCAP_FAKE_HEADER = bytes([
 0xd4, 0xc3, 0xb2, 0xa1,
 0x02, 0x00, 0x00, 0x00,
 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
 0xff, 0xff, 0x00, 0x00,
 0x69, 0x23, 0x00, 0x00,
]) + bytes(12)


@pytest.fixture
def temp_pcap_file(tmp_path):
 """Create a minimal fake PCAP file for upload testing."""
 pcap_path = tmp_path / "test.pcap"
 pcap_path.write_bytes(PCAP_FAKE_HEADER)
 return pcap_path


@pytest.fixture
def temp_csv_file(tmp_path):
 """Create a sample CSV file for feature testing."""
 csv_path = tmp_path / "test_flows.csv"
 df = pd.DataFrame({
 "src_ip": ["192.168.1.1", "192.168.1.2"],
 "dst_ip": ["10.0.0.1", "10.0.0.2"],
 "src_port": [12345, 12346],
 "dst_port": [80, 443],
 "protocol": [6, 6],
 "flow_duration": [1.5, 2.3],
 "total_fwd_packets": [10, 20],
 "total_bwd_packets": [5, 10],
 "total_fwd_bytes": [1500, 3000],
 "total_bwd_bytes": [500, 1000],
 })
 df.to_csv(csv_path, index=False)
 return csv_path


@pytest.fixture
def mock_db_session():
 """Provide a mock SQLAlchemy database session."""
 mock = MagicMock()
 mock.add = MagicMock()
 mock.commit = MagicMock()
 mock.refresh = MagicMock()
 mock.query = MagicMock(return_value=mock)
 mock.close = MagicMock()
 return mock


@pytest.fixture
def mock_redis_client():
 """Provide a mock Redis client."""
 mock = MagicMock()
 mock.get = MagicMock(return_value=None)
 mock.set = MagicMock(return_value=True)
 mock.ping = MagicMock(return_value=True)
 mock.delete = MagicMock(return_value=True)
 mock.exists = MagicMock(return_value=False)
 return mock


@pytest.fixture
def device_agnostic():
 """Fixture that provides a torch device, preferring CPU for tests."""
 import torch
 return torch.device("cpu")


@pytest.fixture(scope="session")
def state_vector_dims():
 """Return the expected state vector dimensionality from docs/06-schema.md."""
 return 32


@pytest.fixture(scope="session")
def mitre_stages():
 """Return the MITRE ATT&CK stage mapping from docs/06-schema.md."""
 return {
 "normal": {
 "stage": 0,
 "mitre_tactics": [],
 "indicators": ["low_port_scan_score", "normal_flow_patterns"],
 },
 "reconnaissance": {
 "stage": 1,
 "mitre_tactics": ["TA0043 - Reconnaissance"],
 "techniques": ["T1595", "T1592", "T1590"],
 },
 "initial_access": {
 "stage": 2,
 "mitre_tactics": ["TA0001 - Initial Access"],
 "techniques": ["T1190", "T1566", "T1133"],
 },
 "lateral_movement": {
 "stage": 3,
 "mitre_tactics": ["TA0008 - Lateral Movement"],
 "techniques": ["T1021", "T1087", "T1047"],
 },
 "command_and_control": {
 "stage": 4,
 "mitre_tactics": ["TA0011 - Command and Control"],
 "techniques": ["T1071", "T1105", "T1095"],
 },
 "exfiltration": {
 "stage": 5,
 "mitre_tactics": ["TA0010 - Exfiltration"],
 "techniques": ["T1041", "T1567", "T1048"],
 },
 }
