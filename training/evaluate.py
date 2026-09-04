"""Model evaluation utilities."""

import logging
import numpy as np
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, confusion_matrix
from typing import Dict, Tuple

logger = logging.getLogger(__name__)


def evaluate_model(model, test_loader, device=None):
    """Evaluate model on test data."""
    model.eval()
    all_preds = []
    all_labels = []

    with torch.no_grad():
        for x, y in test_loader:
            x, y = x.to(device), y.to(device)
            out = model(x)
            if isinstance(out, tuple):
                out = out[0]
            preds = torch.argmax(out, dim=1) if out.shape[-1] > 1 else (out > 0.5).int()
            all_preds.extend(preds.cpu().numpy())
            all_labels.extend(y.cpu().numpy())

    return compute_metrics(np.array(all_labels), np.array(all_preds))


def compute_metrics(y_true, y_pred) -> Dict:
    """Compute classification metrics."""
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "f1": float(f1_score(y_true, y_pred, average="weighted")),
        "precision": float(precision_score(y_true, y_pred, average="weighted", zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, average="weighted", zero_division=0)),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
    }


def print_metrics(metrics: Dict):
    """Print metrics in a formatted way."""
    logger.info("Model Performance:")
    for key, value in metrics.items():
        if key != "confusion_matrix":
            logger.info(f" {key}: {value:.4f}")
