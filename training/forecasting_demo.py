"""Forecasting demo script showing K-step prediction."""

import logging
import numpy as np
import torch
from services.world_model.lstm_model import LSTMDynamicsModel
from services.world_model.transformer_model import (
    TemporalTransformerModel as TransformerDynamicsModel,
)

logger = logging.getLogger(__name__)


def load_model(model_path: str, model_type: str = "lstm", input_dim: int = 32):
    """Load a trained model from disk."""
    if model_type == "lstm":
        model = LSTMDynamicsModel(state_dim=input_dim)
    elif model_type == "transformer":
        model = TransformerDynamicsModel(state_dim=input_dim)
    else:
        raise ValueError(f"Unknown model type: {model_type}")

    model.load_state_dict(torch.load(model_path, map_location="cpu"))
    model.eval()
    return model


def forecast_k_steps(model, initial_state: np.ndarray, k: int = 5) -> np.ndarray:
    """Run K-step forward simulation."""
    state = torch.FloatTensor(initial_state).unsqueeze(0).unsqueeze(0)
    predictions = [initial_state]

    with torch.no_grad():
        for _ in range(k):
            next_state = model(state)
            if isinstance(next_state, tuple):
                next_state = next_state[0]
            next_np = next_state.squeeze().cpu().numpy()
            predictions.append(next_np)
            state = torch.FloatTensor(next_np).unsqueeze(0).unsqueeze(0)

    return np.array(predictions)


def demo():
    """Run forecasting demo with sample data."""
    logger.info("Loading model...")
    model = load_model("models/lstm_dynamics_best.pt", model_type="lstm")

    logger.info("Generating sample initial state...")
    initial = np.random.randn(32)

    logger.info(f"Running 5-step forecast...")
    predictions = forecast_k_steps(model, initial, k=5)

    logger.info("Forecast complete!")
    for i, state in enumerate(predictions):
        logger.info(f" Step {i}: norm={np.linalg.norm(state):.4f}")


if __name__ == "__main__":
    demo()
