"""Integration tests for the full pipeline."""

import pytest
import numpy as np


def test_feature_extraction_pipeline():
    """Test that feature extraction produces valid output."""
    from services.feature_extraction.extractor import FeatureExtractor
    extractor = FeatureExtractor()
    assert extractor is not None


def test_model_inference():
    """Test that model inference works."""
    from models.world_models import LSTMDynamicsModel
    import torch

    model = LSTMDynamicsModel(input_dim=32)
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
