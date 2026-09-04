"""Integration tests for the full NetSentinel AI pipeline."""

import numpy as np
import pytest
import torch


def test_feature_extraction_pipeline():
    """Test that feature extraction produces valid output."""
    from services.feature_extraction.extractor import FeatureExtractor
    extractor = FeatureExtractor()
    assert extractor is not None


def test_model_inference():
    """Test that model inference works (canonical services API)."""
    from services.world_model.lstm_model import LSTMDynamicsModel
    import torch

    model = LSTMDynamicsModel(state_dim=32)
    dummy_input = torch.randn(1, 10, 32)
    output = model(dummy_input)
    assert output.shape == (1, 32)


def test_preprocessing():
    """Test data preprocessing."""
    from training.data_prep import normalize_features
    X_train = np.random.randn(100, 32)
    X_val = np.random.randn(20, 32)
    X_test = np.random.randn(20, 32)

    X_train_scaled, X_val_scaled, X_test_scaled, scaler = normalize_features(X_train, X_val, X_test)
    assert X_train_scaled.shape == (100, 32)
    assert scaler is not None


def test_legacy_models_shim_still_works():
    """Deprecated models.world_models import path keeps working."""
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        from models.world_models import LSTMDynamicsModel as LegacyLSTM

    model = LegacyLSTM(input_dim=32)
    output = model(torch.randn(1, 10, 32))
    assert output.shape == (1, 32)


def test_csv_to_statevec(temp_csv_file):
    """CSV flows carry through extraction into (n, 32) state vectors."""
    from services.feature_extraction.extractor import FeatureExtractor
    from services.world_model.state_representation import StateVectorBuilder

    flows_df = FeatureExtractor().extract_from_csv(temp_csv_file)
    states = StateVectorBuilder().build(flows_df)
    assert states.shape == (len(flows_df), 32)
    assert list(states.columns) == [f"state_{i}" for i in range(32)]


@pytest.mark.slow
def test_forecast_e2e_synthetic(sample_flows_df):
    """State vectors -> LSTM dynamics -> K=5 forecast end to end."""
    from services.prediction.forecaster import AttackForecaster
    from services.world_model.lstm_model import LSTMDynamicsModel
    from services.world_model.state_representation import StateVectorBuilder

    states = StateVectorBuilder().build(sample_flows_df)
    history = torch.tensor(states.values[:10], dtype=torch.float32)
    assert history.shape == (10, 32)

    forecaster = AttackForecaster(LSTMDynamicsModel(state_dim=32))
    result = forecaster.forecast(history, K=5)
    assert len(result["probability_timeline"]) == 5
    assert all(0.0 <= p <= 1.0 for p in result["probability_timeline"])
    assert result["final_stage"] in (
        "normal",
        "reconnaissance",
        "initial_access",
        "lateral_movement",
        "command_and_control",
        "exfiltration",
    )
