"""Explainability tests for NetSentinel AI.

Covers ``services.explainability``: ``ExplanationEngine`` synthetic
fallback (no SHAP / model weights needed — a plain ``torch.nn.Linear``
suffices), explanation-dict keys, human-readable text rendering, and
``AttentionVisualizer`` output structure.
"""

import numpy as np
import pytest
import torch


def _make_engine():
    from services.explainability.shap_explainer import ExplanationEngine

    return ExplanationEngine(model=torch.nn.Linear(32, 1))


def test_explanation_keys_and_tops():
    """explain_prediction returns the full explanation dict schema."""
    engine = _make_engine()
    explanation = engine.explain_prediction(
        np.random.randn(32).astype(np.float32)
    )
    for key in (
        "feature_contributions",
        "top_positive",
        "top_negative",
        "base_value",
        "predicted_value",
        "method",
    ):
        assert key in explanation
    assert len(explanation["top_positive"]) == 5
    assert len(explanation["top_negative"]) == 5
    assert explanation["method"] in ("synthetic_fallback", "shap_deep_explainer")


def test_synthetic_fallback_forced(monkeypatch):
    """With SHAP unavailable the engine uses the synthetic fallback."""
    import services.explainability.shap_explainer as shap_module

    monkeypatch.setattr(shap_module, "_SHAP_AVAILABLE", False)
    engine = shap_module.ExplanationEngine(model=torch.nn.Linear(32, 1))
    explanation = engine.explain_prediction(torch.randn(32))
    assert explanation["method"] == "synthetic_fallback"
    assert explanation["base_value"] == 0.0
    assert len(explanation["feature_contributions"]) == 32


def test_explanation_text_top_positive():
    """generate_explanation_text mentions the Top positive contributors."""
    engine = _make_engine()
    explanation = engine.explain_prediction(
        np.random.randn(32).astype(np.float32)
    )
    text = engine.generate_explanation_text(explanation)
    assert "Top positive" in text
    assert "Top negative" in text
    assert "Predicted value" in text


def test_explain_batch():
    """explain_batch returns one explanation per input row."""
    engine = _make_engine()
    results = engine.explain_batch(np.random.randn(3, 32).astype(np.float32))
    assert len(results) == 3
    assert all("top_positive" in r for r in results)


def test_attention_visualizer_structure():
    """AttentionVisualizer emits nhead/seq_len/summaries for weights."""
    from services.explainability.attention_viz import AttentionVisualizer

    visualizer = AttentionVisualizer(model=object())
    weights = np.random.rand(4, 8, 8).astype(np.float32)
    viz = visualizer.visualize_attention(weights)
    assert viz["nhead"] == 4
    assert viz["seq_len"] == 8
    assert len(viz["head_summaries"]) == 4

    text = visualizer.explain_attention(weights, predicted_stage="reconnaissance")
    assert "reconnaissance" in text
