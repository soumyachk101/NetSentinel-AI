"""LSTM-based dynamics model for NetSentinel AI.

Implements ``LSTMDynamicsModel`` — a two-layer LSTM that learns
the conditional distribution P(S_{t+1} | S_t) over 32-dimensional
network state vectors and supports K-step forward simulation.
"""

from __future__ import annotations

import logging
from typing import Optional, Tuple, Union

import torch
import torch.nn as nn

logger = logging.getLogger(__name__)


class LSTMDynamicsModel(nn.Module):
	"""Two-layer LSTM network for learning network state dynamics.

	Learns the transition function P(S_{t+1} | S_t) from sequential
	32-dimensional state vectors. Supports configurable hidden
	dimensions, layer depth, and dropout regularisation.

	Parameters
	----------
	state_dim : int
		Dimensionality of each state vector. Defaults to 32.
	hidden_dim : int
		LSTM hidden-state dimension. Defaults to 128.
	num_layers : int
		Number of stacked LSTM layers. Defaults to 2.
	dropout : float
		Dropout probability between LSTM layers. Defaults to 0.2.
	"""

	def __init__(
		self,
		state_dim: int = 32,
		hidden_dim: int = 128,
		num_layers: int = 2,
		dropout: float = 0.2,
	) -> None:
		super().__init__()
		if num_layers < 1:
			raise ValueError("num_layers must be >= 1.")
		if dropout < 0.0 or dropout >= 1.0:
			raise ValueError("dropout must be in [0, 1).")

		self.state_dim = state_dim
		self.hidden_dim = hidden_dim
		self.num_layers = num_layers

		self.lstm = nn.LSTM(
			input_size=state_dim,
			hidden_size=hidden_dim,
			num_layers=num_layers,
			batch_first=True,
			dropout=dropout if num_layers > 1 else 0.0,
		)
		self.fc = nn.Linear(hidden_dim, state_dim)

		logger.debug(
			"LSTMDynamicsModel initialised: state_dim=%d, hidden_dim=%d, "
			"num_layers=%d, dropout=%.2f.",
			state_dim, hidden_dim, num_layers, dropout,
		)

	def forward(
		self,
		x: torch.Tensor,
		hidden: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
	) -> torch.Tensor:
		"""Predict the next state vector S_{t+1} given a state sequence.

		Parameters
		----------
		x : torch.Tensor
			Input tensor of shape ``(batch, seq_len, state_dim)``.
		hidden : tuple of torch.Tensor, optional
			Optional initial hidden state ``(h_0, c_0)``.

		Returns
		-------
		torch.Tensor
			Predicted next state of shape ``(batch, state_dim)``.
		"""
		if x.dim() != 3:
			raise ValueError(
				f"Expected input of shape (batch, seq_len, state_dim), got {x.shape}."
			)
		if x.size(2) != self.state_dim:
			raise ValueError(
				f"Expected state_dim={self.state_dim}, got {x.size(2)}."
			)

		lstm_out, _ = self.lstm(x, hidden)
		last_out = lstm_out[:, -1, :]
		predicted = self.fc(last_out)
		return predicted

	def forward_simulation(
		self,
		initial_sequence: torch.Tensor,
		K: int = 5,
	) -> torch.Tensor:
		"""Perform K-step forward simulation starting from a state sequence.

		Parameters
		----------
		initial_sequence : torch.Tensor
			Tensor of shape ``(batch, seq_len, state_dim)``.
		K : int
			Number of future steps to simulate. Defaults to 5.

		Returns
		-------
		torch.Tensor
			Tensor of shape ``(batch, K, state_dim)`` containing the
			simulated state sequence.
		"""
		if K < 1:
			raise ValueError("K must be >= 1.")

		self.eval()
		batch_size = initial_sequence.size(0)
		device = initial_sequence.device

		predictions = []
		current_input = initial_sequence.clone()

		with torch.no_grad():
			for _ in range(K):
				next_state = self.forward(current_input)
				predictions.append(next_state.unsqueeze(1))
				next_state_expanded = next_state.unsqueeze(1)
				current_input = torch.cat(
					[current_input[:, 1:, :], next_state_expanded], dim=1
				)

		result = torch.cat(predictions, dim=1)
		return result

	def get_model_info(self) -> dict:
		"""Return a summary of the model configuration."""
		return {
			"model_type": "LSTMDynamicsModel",
			"state_dim": self.state_dim,
			"hidden_dim": self.hidden_dim,
			"num_layers": self.num_layers,
			"total_params": sum(p.numel() for p in self.parameters()),
			"trainable_params": sum(p.numel() for p in self.parameters() if p.requires_grad),
		}
