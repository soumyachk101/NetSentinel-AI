"""Attack forecaster for NetSentinel AI.

Implements :class:`AttackForecaster` which performs K-step forward
simulation using a learned dynamics model and maps each predicted
state to a MITRE ATT&CK attack stage with an infiltration probability.
"""

from __future__ import annotations

import logging
from typing import Any, Optional, Union

import numpy as np
import torch

from services.prediction.mitre_mapper import MITREStageMapper, ATTACK_STAGE_MAPPING

logger = logging.getLogger(__name__)


class AttackForecaster:
	"""Perform K-step attack forecasting using a learned dynamics model.

	Given a history of 32-dimensional state vectors and a dynamics model
	(LSTM, Transformer, or GNN), the forecaster simulates K future steps
	and computes infiltration probabilities and MITRE stage predictions
	at each step.

	Parameters
	----------
	dynamics_model : nn.Module
		A learned dynamics model with a ``forward_simulation`` method.
	stage_classifier : MITREStageMapper, optional
		MITRE ATT&CK stage mapper. A default instance is created when
		``None`` is provided.
	confidence_decay : float
		Exponential decay factor for confidence weighting across steps.
		Defaults to 0.9.
	device : str or torch.device, optional
		Device for tensor operations. Defaults to CPU.
	"""

	def __init__(
		self,
		dynamics_model: torch.nn.Module,
		stage_classifier: Optional[MITREStageMapper] = None,
		confidence_decay: float = 0.9,
		device: Optional[Union[str, torch.device]] = None,
	) -> None:
		self.dynamics_model = dynamics_model
		self.stage_classifier = stage_classifier or MITREStageMapper()
		self.confidence_decay = confidence_decay
		self._device = torch.device(device) if device else torch.device("cpu")

		if next(dynamics_model.parameters()).device != self._device:
			dynamics_model = dynamics_model.to(self._device)
		self.dynamics_model = dynamics_model

		logger.debug(
			"AttackForecaster initialised with confidence_decay=%.2f on %s.",
			confidence_decay, self._device,
		)

	def forecast(
		self,
		state_history: Union[np.ndarray, torch.Tensor],
		K: int = 5,
	) -> dict[str, Any]:
		"""Run a K-step forward simulation and return structured predictions.

		Parameters
		----------
		state_history : np.ndarray or torch.Tensor
			Sequence of past states of shape ``(seq_len, state_dim)`` or
			``(batch, seq_len, state_dim)``.
		K : int
			Number of future steps to simulate. Defaults to 5.

		Returns
		-------
		dict
			Forecast result with keys: ``probability_timeline``,
			``predicted_stages``, ``stage_details``, ``final_probability``,
			``final_stage``, ``simulated_states``.
		"""
		if K < 1:
			raise ValueError("K must be >= 1.")

		state_history = self._to_tensor(state_history)
		if state_history.dim() == 2:
			state_history = state_history.unsqueeze(0)

		seq_len = state_history.size(1)
		if seq_len < 2:
			logger.warning(
				"State history has only %d step(s). Minimum 2 recommended.", seq_len
			)

		logger.info("Running %d-step forecast simulation.", K)

		self.dynamics_model.eval()
		with torch.no_grad():
			simulated = self.dynamics_model.forward_simulation(state_history, K=K)

		simulated_np = simulated.squeeze(0).cpu().numpy()

		probability_timeline = []
		predicted_stages = []
		stage_details = []

		for step in range(K):
			state_vec = simulated_np[step]
			step_confidence = self.confidence_decay ** (step + 1)
			prob = self._infiltration_probability(state_vec) * step_confidence
			stage_result = self.stage_classifier.map_stage(self._state_to_features(state_vec))

			probability_timeline.append(float(prob))
			predicted_stages.append(stage_result["stage"])
			stage_details.append(stage_result)

		final_probability = float(probability_timeline[-1])
		final_stage = predicted_stages[-1]

		logger.info(
			"Forecast complete: final_prob=%.4f, final_stage=%s.",
			final_probability, final_stage,
		)

		return {
			"probability_timeline": probability_timeline,
			"predicted_stages": predicted_stages,
			"stage_details": stage_details,
			"final_probability": final_probability,
			"final_stage": final_stage,
			"simulated_states": simulated_np,
			"K": K,
			"confidence_decay": self.confidence_decay,
		}

	def forecast_batch(
		self,
		state_histories: list[Union[np.ndarray, torch.Tensor]],
		K: int = 5,
	) -> list[dict[str, Any]]:
		"""Run forecasting over a batch of state histories.

		Parameters
		----------
		state_histories : list of np.ndarray or torch.Tensor
			Each element is a state sequence of shape ``(seq_len, state_dim)``.
		K : int
			Number of simulation steps.

		Returns
		-------
		list of dict
			Individual forecast results for each history.
		"""
		results = []
		for i, history in enumerate(state_histories):
			try:
				result = self.forecast(history, K=K)
				results.append(result)
			except Exception as exc:
				logger.error("Forecast failed for history %d: %s", i, exc)
				results.append(
					{
						"probability_timeline": [],
						"predicted_stages": [],
						"stage_details": [],
						"final_probability": 0.0,
						"final_stage": "normal",
						"simulated_states": np.empty((0, 32)),
						"K": K,
						"error": str(exc),
					}
				)
		return results

	def _infiltration_probability(self, state: np.ndarray) -> float:
		"""Compute an infiltration risk score from a 32-dim state vector.

		Parameters
		----------
		state : np.ndarray
			Single 32-dimensional state vector.

		Returns
		-------
		float
			Risk score in [0, 1].
		"""
		if state.size < 32:
			return 0.0

		weights = {
			"port_scan": 0.25,
			"syn_flood": 0.20,
			"ack_flood": 0.15,
			"retransmission": 0.15,
			"failed_conn": 0.10,
			"entropy": 0.15,
		}

		score = (
			weights["port_scan"] * state[18]
			+ weights["syn_flood"] * state[19]
			+ weights["ack_flood"] * state[20]
			+ weights["retransmission"] * state[21]
			+ weights["failed_conn"] * state[25]
			+ weights["entropy"] * state[30]
		)

		return float(np.clip(score, 0.0, 1.0))

	@staticmethod
	def _state_to_features(state: np.ndarray) -> dict[str, float]:
		"""Convert a 32-dimensional state vector back to a feature dictionary.

		Parameters
		----------
		state : np.ndarray
			State vector of shape ``(32,)``.

		Returns
		-------
		dict
			Feature name to value mapping.
		"""
		feature_names = [
			"n_active_flows", "n_new_flows", "n_closed_flows",
			"mean_flow_duration", "std_flow_duration",
			"mean_bytes_per_flow", "std_bytes_per_flow",
			"mean_packets_per_flow", "std_packets_per_flow",
			"total_bytes", "total_packets",
			"bytes_per_sec", "packets_per_sec",
			"syn_ratio", "ack_ratio", "fin_ratio", "rst_ratio", "psh_ratio",
			"port_scan_score", "syn_flood_score", "ack_flood_score",
			"retransmission_rate",
			"unique_src_ips", "unique_dst_ips",
			"new_connections_per_sec", "failed_connections_ratio",
			"mean_ttl", "std_ttl", "mean_tcp_window",
			"avg_payload_size", "payload_entropy_mean", "dst_port_entropy",
		]

		result = {}
		for i, name in enumerate(feature_names):
			if i < state.size:
				result[name] = float(state[i])
		return result

	def _to_tensor(
		self, data: Union[np.ndarray, torch.Tensor]
	) -> torch.Tensor:
		"""Convert numpy arrays to tensors on the correct device."""
		if isinstance(data, np.ndarray):
			return torch.tensor(data, dtype=torch.float32, device=self._device)
		if isinstance(data, torch.Tensor):
			return data.to(self._device)
		raise TypeError(
			f"Expected np.ndarray or torch.Tensor, got {type(data).__name__}."
		)
