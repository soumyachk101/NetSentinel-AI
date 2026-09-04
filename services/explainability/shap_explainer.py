"""SHAP-based explainability for NetSentinel AI.

Implements the :class:`ExplanationEngine` which uses SHAP
DeepExplainer to produce feature attributions for model predictions.
Falls back gracefully when SHAP is not installed.
"""

from __future__ import annotations

import logging
from typing import Any, Optional, Union

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

_SHAP_AVAILABLE = False
try:
	import shap
	import torch
	_SHAP_AVAILABLE = True
except ImportError:
	logger.warning(
		"SHAP or torch is not installed. "
		"ExplanationEngine will return synthetic explanations."
	)


class ExplanationEngine:
	"""Generate SHAP-based feature attribution explanations.

	Wraps SHAP's DeepExplainer (for PyTorch models) to produce
	per-feature contribution scores, then surfaces the most positive
	and negative contributions for human-readable interpretation.

	Parameters
	----------
	model : nn.Module
		The PyTorch model to explain. Must implement ``forward()``.
	background_data : np.ndarray or torch.Tensor, optional
		Representative background dataset used by DeepExplainer.
		If ``None`` and SHAP is available, a small random sample is
		generated. Ignored when SHAP is unavailable.
	feature_names : list of str, optional
		Human-readable names for each input feature dimension.
		Defaults to ``["feature_0", ...]``.
	"""

	def __init__(
		self,
		model: Any,
		background_data: Optional[Union[np.ndarray, torch.Tensor]] = None,
		feature_names: Optional[list[str]] = None,
	) -> None:
		self.model = model
		self.background_data = background_data
		self.feature_names = feature_names or [
			f"feature_{i}" for i in range(32)
		]

		if not _SHAP_AVAILABLE:
			logger.warning(
				"SHAP is not available. "
				"Explanations will be synthetic (no real attributions)."
			)

	def explain_prediction(
		self,
		input_features: Union[np.ndarray, torch.Tensor],
	) -> dict[str, Any]:
		"""Explain a single model prediction using SHAP DeepExplainer.

		Parameters
		----------
		input_features : np.ndarray or torch.Tensor
			Input tensor of shape ``(state_dim,)`` or ``(1, state_dim)``.

		Returns
		-------
		dict
			Explanation dictionary with keys:
			``feature_contributions``, ``top_positive``, ``top_negative``,
			``base_value``, ``predicted_value``, ``method``.
		"""
		input_tensor = self._to_tensor(input_features)

		if not _SHAP_AVAILABLE:
			return self._synthetic_explanation(input_tensor)

		try:
			return self._shap_explanation(input_tensor)
		except Exception as exc:
			logger.error("SHAP explanation failed: %s", exc)
			return self._synthetic_explanation(input_tensor)

	def explain_batch(
		self,
		input_batch: Union[np.ndarray, torch.Tensor],
	) -> list[dict[str, Any]]:
		"""Explain a batch of predictions.

		Parameters
		----------
		input_batch : np.ndarray or torch.Tensor
			Batch of inputs of shape ``(batch, state_dim)``.

		Returns
		-------
		list of dict
			Per-sample explanation dictionaries.
		"""
		batch_tensor = self._to_tensor(input_batch)
		if batch_tensor.dim() == 1:
			batch_tensor = batch_tensor.unsqueeze(0)

		results = []
		for i in range(batch_tensor.size(0)):
			single = batch_tensor[i]
			result = self.explain_prediction(single)
			results.append(result)
		return results

	def _shap_explanation(
		self,
		input_tensor: torch.Tensor,
	) -> dict[str, Any]:
		"""Run SHAP DeepExplainer on the input."""
		background = self._get_background(input_tensor)

		explainer = shap.DeepExplainer(self.model, background)
		shap_values = explainer.shap_values(input_tensor)

		if isinstance(shap_values, list):
			shap_arr = shap_values[0].squeeze()
		else:
			shap_arr = np.array(shap_values).squeeze()

		if shap_arr.ndim == 0:
			shap_arr = np.array([shap_arr])

		feature_contributions = {}
		for i, name in enumerate(self.feature_names):
			if i < len(shap_arr):
				feature_contributions[name] = float(shap_arr[i])

		sorted_contrib = sorted(
			feature_contributions.items(), key=lambda x: x[1], reverse=True
		)
		top_positive = sorted_contrib[:5]
		top_negative = sorted_contrib[-5:][::-1]

		base_val = float(np.mean(explainer.expected_value))
		pred_val = base_val + sum(feature_contributions.values())

		return {
			"feature_contributions": feature_contributions,
			"top_positive": top_positive,
			"top_negative": top_negative,
			"base_value": base_val,
			"predicted_value": float(pred_val),
			"method": "shap_deep_explainer",
		}

	def _synthetic_explanation(
		self,
		input_tensor: torch.Tensor,
	) -> dict[str, Any]:
		"""Generate a synthetic explanation when SHAP is unavailable."""
		values = input_tensor.squeeze().cpu().numpy()
		if values.ndim == 0:
			values = np.array([values])

		feature_contributions = {}
		for i, name in enumerate(self.feature_names):
			if i < len(values):
				feature_contributions[name] = float(values[i] * 0.1)

		sorted_contrib = sorted(
			feature_contributions.items(), key=lambda x: x[1], reverse=True
		)
		top_positive = sorted_contrib[:5]
		top_negative = sorted_contrib[-5:][::-1]

		return {
			"feature_contributions": feature_contributions,
			"top_positive": top_positive,
			"top_negative": top_negative,
			"base_value": 0.0,
			"predicted_value": float(np.sum(values)),
			"method": "synthetic_fallback",
		}

	def set_background_data(
		self,
		background_data: Union[np.ndarray, torch.Tensor],
	) -> None:
		"""Set or update the background dataset for SHAP DeepExplainer.

		Parameters
		----------
		background_data : np.ndarray or torch.Tensor
			Representative samples of shape ``(n_samples, state_dim)``.
		"""
		self.background_data = self._to_tensor(background_data)
		logger.debug(
			"Background data updated: shape=%s.",
			tuple(self.background_data.shape),
		)

	def _get_background(self, input_tensor: torch.Tensor) -> torch.Tensor:
		"""Return background data, generating a synthetic one if needed."""
		if self.background_data is not None:
			return self.background_data.to(input_tensor.device)

		synth = torch.zeros(50, input_tensor.size(-1), device=input_tensor.device)
		logger.debug("Using synthetic background of shape %s.", tuple(synth.shape))
		return synth

	def generate_explanation_text(
		self,
		explanation: dict[str, Any],
	) -> str:
		"""Produce a human-readable explanation string from an explanation dict.

		Parameters
		----------
		explanation : dict
			Explanation dictionary from :meth:`explain_prediction`.

		Returns
		-------
		str
			Human-readable summary of the top contributing features.
		"""
		lines = []
		lines.append(
			f"Prediction method: {explanation.get('method', 'unknown')}"
		)
		lines.append(
			f"Predicted value: {explanation.get('predicted_value', 0.0):.4f}"
		)

		if explanation.get("top_positive"):
			lines.append("Top positive contributors:")
			for name, val in explanation["top_positive"]:
				lines.append(f" + {name}: {val:+.4f}")

		if explanation.get("top_negative"):
			lines.append("Top negative contributors:")
			for name, val in explanation["top_negative"]:
				lines.append(f" - {name}: {val:+.4f}")

		return "\n".join(lines)

	@staticmethod
	def _to_tensor(
		data: Union[np.ndarray, torch.Tensor, list]
	) -> torch.Tensor:
		"""Convert input data to a float32 tensor on CPU."""
		if isinstance(data, torch.Tensor):
			return data.detach().cpu().float()
		if isinstance(data, np.ndarray):
			return torch.tensor(data, dtype=torch.float32)
		if isinstance(data, list):
			return torch.tensor(data, dtype=torch.float32)
		raise TypeError(
			f"Cannot convert {type(data).__name__} to tensor."
		)
