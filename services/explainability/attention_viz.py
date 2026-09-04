"""Attention weight visualisation for the Temporal Transformer.

Implements :class:`AttentionVisualizer` which extracts, normalises,
and presents attention weights from the Temporal Transformer as
JSON-serialisable data structures and human-readable explanation
strings.
"""

from __future__ import annotations

import logging
from typing import Any, Optional

import numpy as np
import torch

logger = logging.getLogger(__name__)


class AttentionVisualizer:
	"""Extract and visualise attention weights from a Temporal Transformer.

	Provides methods to retrieve attention weights from specific
	Transformer layers, produce JSON-serialisable representations, and
	generate human-readable summaries for the NetSentinel AI dashboard.

	Parameters
	----------
	model : nn.Module
		A :class:`~services.world_model.transformer_model.TemporalTransformerModel`
		instance with accessible ``get_attention_weights`` method.
	feature_names : list of str, optional
		Names for each of the 32 state vector features. Defaults to
		``["state_0", ..., "state_31"]``.
	time_step_labels : list of str, optional
		Labels for each time step in the sequence. Defaults to
		``["t-4", "t-3", "t-2", "t-1", "t"]``.
	"""

	def __init__(
		self,
		model: Any,
		feature_names: Optional[list[str]] = None,
		time_step_labels: Optional[list[str]] = None,
	) -> None:
		self.model = model
		self.feature_names = feature_names or [f"state_{i}" for i in range(32)]
		self.time_step_labels = time_step_labels or [
			"t-4", "t-3", "t-2", "t-1", "t"
		]

	def visualize_attention(
		self,
		attention_weights: Union[np.ndarray, torch.Tensor],
		time_steps: Optional[list[str]] = None,
	) -> dict[str, Any]:
		"""Produce a JSON-serialisable attention visualisation.

		Parameters
		----------
		attention_weights : np.ndarray or torch.Tensor
			Raw attention weight tensor of shape
			``(nhead, seq_len, seq_len)`` or ``(batch, nhead, seq_len, seq_len)``.
		time_steps : list of str, optional
			Labels for the time steps.

		Returns
		-------
		dict
			JSON-serialisable attention map with keys:
			``nhead``, ``seq_len``, ``layers``, ``head_summaries``.
		"""
		aw = self._to_numpy(attention_weights)

		aw_min = aw.min()
		aw_max = aw.max()
		if aw_max > aw_min:
			aw = (aw - aw_min) / (aw_max - aw_min)

		if aw.ndim == 3:
			nhead, seq_len, _ = aw.shape
			layers = [{"head": h, "weights": aw[h].tolist()} for h in range(nhead)]
		elif aw.ndim == 4:
			batch, nhead, seq_len, _ = aw.shape
			layers = []
			for b in range(batch):
				for h in range(nhead):
					layers.append(
						{
							"batch": b,
							"head": h,
							"weights": aw[b, h].tolist(),
						}
					)
		else:
			logger.warning("Unexpected attention weight shape: %s.", aw.shape)
			nhead, seq_len = 1, aw.shape[-1]
			layers = [{"weights": aw.tolist()}]

		head_summaries = []
		for layer in layers:
			weights = np.array(layer["weights"])
			head_summaries.append(
				{
					"head": layer.get("head", 0),
					"max_attention": float(weights.max()),
					"mean_attention": float(weights.mean()),
					"entropy": float(self._attention_entropy(weights)),
					"top_time_pairs": self._top_attention_pairs(
						weights, time_steps or self.time_step_labels
					),
				}
			)

		return {
			"nhead": nhead,
			"seq_len": seq_len,
			"layers": layers,
			"head_summaries": head_summaries,
			"time_step_labels": time_steps or self.time_step_labels,
		}

	def explain_attention(
		self,
		attention_weights: Union[np.ndarray, torch.Tensor],
		predicted_stage: str = "unknown",
	) -> str:
		"""Generate a human-readable explanation string for attention weights.

		Parameters
		----------
		attention_weights : np.ndarray or torch.Tensor
			Raw attention weights from the Transformer.
		predicted_stage : str
			The attack stage predicted by the forecaster.

		Returns
		-------
		str
			Human-readable summary.
		"""
		aw = self._to_numpy(attention_weights)
		aw = self._normalise(aw)

		if aw.ndim >= 2:
			last_attn = aw[..., -1, :]
		else:
			last_attn = aw

		if last_attn.ndim > 1:
			last_attn = last_attn.flatten()

		max_idx = int(last_attn.argmax())
		max_val = float(last_attn[max_idx])
		labels = self.time_step_labels

		time_label = labels[max_idx] if max_idx < len(labels) else f"t-{max_idx}"

		feature_dims = min(5, len(self.feature_names))
		candidate_features = list(enumerate(self.feature_names[:feature_dims]))
		candidate_features.sort(
			key=lambda x: last_attn[x[0]] if x[0] < len(last_attn) else 0.0,
			reverse=True,
		)
		top_features = candidate_features[:3]

		explanation_lines = [
			f"Predicted stage: {predicted_stage}.",
			f"The model attended most strongly to the time step '{time_label}' "
			f"with attention weight {max_val:.3f}.",
			"Key features influencing attention:",
		]
		for idx, name in top_features:
			val = float(last_attn[idx]) if idx < len(last_attn) else 0.0
			explanation_lines.append(f" - {name}: {val:.3f}")

		return "\n".join(explanation_lines)

	@staticmethod
	def _to_numpy(data: Union[np.ndarray, torch.Tensor]) -> np.ndarray:
		"""Convert attention weights to a numpy array."""
		if isinstance(data, torch.Tensor):
			return data.detach().cpu().numpy()
		return np.array(data)

	@staticmethod
	def _normalise(arr: np.ndarray) -> np.ndarray:
		"""Clamp and normalise an array to [0, 1]."""
		arr_min = arr.min()
		arr_max = arr.max()
		if arr_max > arr_min:
			return (arr - arr_min) / (arr_max - arr_min)
		return arr - arr_min

	@staticmethod
	def _attention_entropy(weights: np.ndarray) -> float:
		"""Compute the entropy of an attention weight matrix."""
		flat = weights.flatten()
		flat = flat / (flat.sum() + 1e-12)
		return float(-np.sum(flat * np.log2(flat + 1e-12)))

	@staticmethod
	def _top_attention_pairs(
		weights: np.ndarray,
		labels: list[str],
		top_k: int = 5,
	) -> list[dict[str, Any]]:
		"""Find the top-k (query, key) attention pairs."""
		seq_len = weights.shape[-1]
		pairs = []
		for i in range(seq_len):
			for j in range(seq_len):
				val = float(weights[i, j]) if i < weights.shape[0] and j < weights.shape[1] else 0.0
				pairs.append(
					{
						"query": labels[i] if i < len(labels) else f"t{i}",
						"key": labels[j] if j < len(labels) else f"t{j}",
						"weight": val,
					}
				)
		pairs.sort(key=lambda x: x["weight"], reverse=True)
		return pairs[:top_k]

	def generate_html_heatmap(
		self,
		attention_weights: Union[np.ndarray, torch.Tensor],
	) -> str:
		"""Generate a minimal HTML table heatmap of attention weights.

		Parameters
		----------
		attention_weights : np.ndarray or torch.Tensor
			Attention weight tensor of shape ``(seq_len, seq_len)``.

		Returns
		-------
		str
			HTML string rendering the attention heatmap.
		"""
		aw = self._normalise(self._to_numpy(attention_weights))
		if aw.ndim > 2:
			aw = aw[0]
		seq_len = aw.shape[0]
		labels = self.time_step_labels[:seq_len]

		cells = []
		for i in range(seq_len):
			row_cells = []
			for j in range(seq_len):
				val = aw[i, j]
				intensity = int(val * 240)
				bg = f"rgb({intensity}, {intensity}, {intensity + 15})"
				label = labels[j] if j < len(labels) else f"t{j}"
				row_cells.append(
					f'<td style="background:{bg};padding:8px;text-align:center;'
					f'font-family:monospace;">{val:.2f}<br><small>{label}</small></td>'
				)
			cells.append("<tr>" + "".join(row_cells) + "</tr>")

		headers = "".join(
			f"<th style='padding:6px;'>{labels[i] if i < len(labels) else f't{i}'}</th>"
			for i in range(seq_len)
		)

		html = (
			"<table style='border-collapse:collapse;'>"
			f"<tr>{headers}</tr>"
			+ "".join(cells)
			+ "</table>"
		)
		return html
