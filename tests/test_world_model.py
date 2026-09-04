"""Test suite for NetSentinel AI components."""

import pytest
import numpy as np


def test_prediction_service():
    from services.prediction.forecaster import AttackForecaster
    from models.world_models import LSTMDynamicsModel
    import torch

    lstm = LSTMDynamicsModel(input_dim=32)
    classifier = torch.nn.Linear(32, 6)
    forecaster = AttackForecaster(lstm, classifier)

    history = torch.randn(10, 32)
    result = forecaster.forecast(history, K=5)
    assert "probability_timeline" in result
    assert len(result["probability_timeline"]) == 5


def test_explainability():
    from services.explainability.shap_explainer import ExplanationEngine
    engine = ExplanationEngine()
    assert engine is not None


def test_world_model():
    from models.world_models import TransformerDynamicsModel
    import torch

    model = TransformerDynamicsModel(input_dim=32)
    x = torch.randn(2, 10, 32)
    out = model(x)
    assert out.shape == (2, 32)


def test_feature_extraction():
    from services.feature_extraction.packet_features import extract_packet_features
    assert callable(extract_packet_features)


def test_mitre_mapper():
    from services.prediction.mitre_mapper import MITREMapper
    mapper = MITREMapper()
    assert mapper is not None
