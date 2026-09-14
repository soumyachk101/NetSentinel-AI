"""Feature extraction tests for NetSentinel AI.

Covers the ``services.feature_extraction`` package:
``FeatureExtractor`` orchestration, ``FlowFeatureExtractor`` columns,
``PacketFeatureExtractor`` callability, CSV ingestion and empty-input
handling. No network, DB, or model weights required.
"""

import pandas as pd
import pytest


def test_extractor_init_defaults(tmp_path):
    """FeatureExtractor exposes sane defaults and sub-extractors."""
    from services.feature_extraction.extractor import FeatureExtractor

    extractor = FeatureExtractor(output_dir=tmp_path / "features")
    assert extractor.time_window_seconds == 60
    assert extractor.flow_extractor is not None
    assert extractor.packet_extractor is not None
    assert (tmp_path / "features").exists()


def test_extract_from_csv(temp_csv_file):
    """extract_from_csv loads a flow CSV via the conftest fixture."""
    from services.feature_extraction.extractor import FeatureExtractor

    extractor = FeatureExtractor()
    df = extractor.extract_from_csv(temp_csv_file)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert "src_ip" in df.columns
    assert "dst_ip" in df.columns


def test_extract_dispatch_and_errors(tmp_path):
    """extract() dispatches on suffix and raises on bad input."""
    from services.feature_extraction.extractor import FeatureExtractor

    extractor = FeatureExtractor()
    csv_path = tmp_path / "flows.csv"
    pd.DataFrame({"src_ip": ["10.0.0.1"], "dst_ip": ["10.0.0.2"]}).to_csv(
        csv_path, index=False
    )
    dispatched = extractor.extract(csv_path)
    assert len(dispatched) == 1

    with pytest.raises(ValueError):
        extractor.extract(tmp_path / "flows.txt")
    with pytest.raises(FileNotFoundError):
        extractor.extract_from_csv(tmp_path / "missing.csv")


def test_packet_extractor_callable():
    """PacketFeatureExtractor class and its extract method are callable."""
    from services.feature_extraction.packet_features import PacketFeatureExtractor

    assert callable(PacketFeatureExtractor)
    assert callable(PacketFeatureExtractor().extract)
    assert len(PacketFeatureExtractor.FEATURE_COLUMNS) >= 10


def test_flow_feature_columns():
    """Flow extractor exposes >= 20 canonical feature columns."""
    from services.feature_extraction.flow_features import FlowFeatureExtractor

    cols = FlowFeatureExtractor.FEATURE_COLUMNS
    assert len(cols) >= 20
    for required in (
        "src_ip",
        "dst_ip",
        "flow_duration",
        "total_fwd_packets",
        "port_scan_score",
    ):
        assert required in cols


def test_empty_input_handling(tmp_path):
    """Empty packet lists / header-only CSVs yield empty DataFrames."""
    from services.feature_extraction.extractor import FeatureExtractor
    from services.feature_extraction.flow_features import FlowFeatureExtractor
    from services.feature_extraction.packet_features import PacketFeatureExtractor

    flow_df = FlowFeatureExtractor().extract([])
    assert isinstance(flow_df, pd.DataFrame)
    assert flow_df.empty
    assert list(flow_df.columns) == FlowFeatureExtractor.FEATURE_COLUMNS

    packet_df = PacketFeatureExtractor().extract([])
    assert isinstance(packet_df, pd.DataFrame)
    assert packet_df.empty

    empty_csv = tmp_path / "empty.csv"
    pd.DataFrame(columns=["src_ip", "dst_ip"]).to_csv(empty_csv, index=False)
    assert FeatureExtractor().extract_from_csv(empty_csv).empty


@pytest.mark.slow
def test_flow_extraction_from_scapy_packets():
    """Real Scapy packets aggregate into a single flow row."""
    scapy = pytest.importorskip("scapy.all")
    from services.feature_extraction.flow_features import FlowFeatureExtractor

    packets = []
    for i in range(3):
        # sport < dport so the extractor counts these as forward packets.
        pkt = scapy.IP(src="192.168.1.10", dst="10.0.0.5") / scapy.TCP(
            sport=443, dport=54321, flags="S"
        )
        pkt.time = 1700000000.0 + i * 0.01
        packets.append(pkt)

    df = FlowFeatureExtractor().extract(packets)
    assert len(df) == 1
    assert int(df.iloc[0]["total_fwd_packets"]) == 3
    assert df.iloc[0]["src_ip"] == "192.168.1.10"
