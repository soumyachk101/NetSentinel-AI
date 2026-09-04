"""Prediction tests for NetSentinel AI.

Covers ``services.prediction``: ``AttackForecaster`` K-step forecasts
(probability timeline length + [0, 1] bounds) and ``MITREStageMapper``
normal-vs-recon mapping plus confidence-threshold boundary behaviour.
"""

import pytest
import torch


def _make_forecaster():
    from services.prediction.forecaster import AttackForecaster
    from services.world_model.lstm_model import LSTMDynamicsModel

    return AttackForecaster(LSTMDynamicsModel(state_dim=32))


def test_forecast_k5_timeline():
    """Forecast with K=5 returns 5 probabilities, each in [0, 1]."""
    forecaster = _make_forecaster()
    history = torch.randn(10, 32)
    result = forecaster.forecast(history, K=5)

    assert len(result["probability_timeline"]) == 5
    assert len(result["predicted_stages"]) == 5
    for prob in result["probability_timeline"]:
        assert 0.0 <= prob <= 1.0
    assert 0.0 <= result["final_probability"] <= 1.0
    assert result["simulated_states"].shape == (5, 32)


def test_forecast_accepts_numpy():
    """Forecast accepts a numpy history array as well as tensors."""
    import numpy as np

    forecaster = _make_forecaster()
    result = forecaster.forecast(np.random.randn(10, 32).astype("float32"), K=3)
    assert len(result["probability_timeline"]) == 3


def test_forecast_rejects_bad_k():
    """Forecast raises for K < 1."""
    forecaster = _make_forecaster()
    with pytest.raises(ValueError):
        forecaster.forecast(torch.randn(10, 32), K=0)


def test_mitre_normal_vs_recon():
    """Benign features map to normal; port_scan_score 0.9 maps to recon."""
    from services.prediction.mitre_mapper import MITREStageMapper

    mapper = MITREStageMapper()
    normal = mapper.map_stage({"port_scan_score": 0.0, "unique_dst_ips": 1.0})
    assert normal["stage"] == "normal"
    assert normal["stage_id"] == 0

    recon = mapper.map_stage({"port_scan_score": 0.9, "unique_dst_ips": 1.0})
    assert recon["stage"] == "reconnaissance"
    assert recon["stage_id"] == 1
    assert "TA0043 - Reconnaissance" in recon["mitre_tactics"]


def test_mitre_threshold_boundary():
    """Confidence 0.5 < 0.7 threshold stays normal; 0.9 clears it."""
    from services.prediction.mitre_mapper import MITREStageMapper

    mapper = MITREStageMapper(confidence_threshold=0.7)
    below = mapper.map_stage({"port_scan_score": 0.5})
    assert below["stage"] == "normal"

    above = mapper.map_stage({"port_scan_score": 0.9})
    assert above["stage"] == "reconnaissance"


def test_mitre_threshold_exact_boundary():
    """Confidence exactly at the threshold still triggers (strict <)."""
    from services.prediction.mitre_mapper import MITREStageMapper

    mapper = MITREStageMapper(confidence_threshold=0.7)
    assert mapper.map_stage({"port_scan_score": 0.7})["stage"] == "reconnaissance"
    assert mapper.map_stage({"port_scan_score": 0.69})["stage"] == "normal"
