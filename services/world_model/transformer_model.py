"""Temporal Transformer dynamics model for NetSentinel AI.

Implements ``TemporalTransformerModel`` — a causal self-attention
Transformer that learns P(S_{t+1} | S_t) over 32-dimensional state
vectors and supports K-step forward simulation.
"""

from __future__ import annotations

import logging
import math
from typing import Optional

import torch
import torch.nn as nn

logger = logging.getLogger(__name__)


class PositionalEncoding(nn.Module):
	"""Sinusoidal positional encoding for Transformer inputs.

	Adds position-dependent sinusoidal signals to the input embeddings
	so the model can distinguish temporal order without recurrence.

	Parameters
	----------
	d_model : int
		Model embedding dimension. Defaults to 256.
	dropout : float
		Dropout probability applied after adding positional encoding.
		Defaults to 0.1.
	max_len : int
		Maximum sequence length to pre-compute encodings for.
		Defaults to 1024.
	"""

	def __init__(
		self,
		d_model: int = 256,
		dropout: float = 0.1,
		max_len: int = 1024,
	) -> None:
		super().__init__()
		self.dropout = nn.Dropout(p=dropout)

		pe = torch.zeros(max_len, d_model)
		position = torch.arange(0, max_len, dtype=torch.float32).unsqueeze(1)
		div_term = torch.exp(
			torch.arange(0, d_model, 2, dtype=torch.float32)
			* (-math.log(10000.0) / d_model)
		)

		pe[:, 0::2] = torch.sin(position * div_term)
		pe[:, 1::2] = torch.cos(position * div_term)
		pe = pe.unsqueeze(0)
		self.register_buffer("pe", pe)

	def forward(self, x: torch.Tensor) -> torch.Tensor:
		"""Add positional encoding to input embeddings.

		Parameters
		----------
		x : torch.Tensor
			Input of shape ``(batch, seq_len, d_model)``.

		Returns
		-------
		torch.Tensor
			Position-encoded tensor of the same shape.
		"""
		x = x + self.pe[:, : x.size(1), :]
		return self.dropout(x)


class TemporalTransformerModel(nn.Module):
	"""Causal self-attention Transformer for temporal state dynamics.

	Learns P(S_{t+1} | S_t) by attending over a window of past state
	vectors using causal (masked) self-attention.

	Parameters
	----------
	state_dim : int
		Dimensionality of each state vector. Defaults to 32.
	d_model : int
		Transformer embedding dimension. Defaults to 256.
	nhead : int
		Number of attention heads. Defaults to 8.
	num_layers : int
		Number of Transformer encoder layers (4-6 recommended).
		Defaults to 6.
	dropout : float
		Dropout probability. Defaults to 0.1.
	max_seq_len : int
		Maximum sequence length for positional encoding.
		Defaults to 1024.
	"""

	def __init__(
		self,
		state_dim: int = 32,
		d_model: int = 256,
		nhead: int = 8,
		num_layers: int = 6,
		dropout: float = 0.1,
		max_seq_len: int = 1024,
	) -> None:
		super().__init__()
		if d_model % nhead != 0:
			raise ValueError(f"d_model ({d_model}) must be divisible by nhead ({nhead}).")

		self.state_dim = state_dim
		self.d_model = d_model
		self.nhead = nhead
		self.num_layers = num_layers

		self.input_proj = nn.Linear(state_dim, d_model)
		self.pos_encoder = PositionalEncoding(d_model, dropout, max_seq_len)

		encoder_layer = nn.TransformerEncoderLayer(
			d_model=d_model,
			nhead=nhead,
			dim_feedforward=d_model * 4,
			dropout=dropout,
			batch_first=True,
			activation="relu",
		)
		self.transformer = nn.TransformerEncoder(
			encoder_layer,
			num_layers=num_layers,
		)
		self.output_proj = nn.Linear(d_model, state_dim)

		logger.debug(
			"TemporalTransformerModel initialised: state_dim=%d, d_model=%d, "
			"nhead=%d, num_layers=%d, dropout=%.2f.",
			state_dim, d_model, nhead, num_layers, dropout,
		)

	def forward(
		self,
		x: torch.Tensor,
		src_key_padding_mask: Optional[torch.Tensor] = None,
	) -> torch.Tensor:
		"""Predict the next state vector given a state sequence.

		Parameters
		----------
		x : torch.Tensor
			Input tensor of shape ``(batch, seq_len, state_dim)``.
		src_key_padding_mask : torch.Tensor, optional
			Padding mask of shape ``(batch, seq_len)``.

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

		x = self.input_proj(x)
		x = self.pos_encoder(x)

		seq_len = x.size(1)
		causal_mask = nn.Transformer.generate_square_subsequent_mask(
			seq_len, device=x.device
		)

		encoded = self.transformer(
			x,
			mask=causal_mask,
			src_key_padding_mask=src_key_padding_mask,
		)
		last_token = encoded[:, -1, :]
		predicted = self.output_proj(last_token)
		return predicted

	def forward_simulation(
		self,
		initial_sequence: torch.Tensor,
		K: int = 5,
	) -> torch.Tensor:
		"""Perform K-step forward simulation.

		Parameters
		----------
		initial_sequence : torch.Tensor
			Tensor of shape ``(batch, seq_len, state_dim)``.
		K : int
			Number of prediction steps. Defaults to 5.

		Returns
		-------
		torch.Tensor
			Predicted future states of shape ``(batch, K, state_dim)``.
		"""
		if K < 1:
			raise ValueError("K must be >= 1.")

		self.eval()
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

		return torch.cat(predictions, dim=1)

	def get_attention_weights(
		self,
		x: torch.Tensor,
		layer: int = -1,
	) -> torch.Tensor:
		"""Extract attention weights from a specific Transformer layer.

		Parameters
		----------
		x : torch.Tensor
			Input of shape ``(batch, seq_len, state_dim)``.
		layer : int
			Which encoder layer to extract attention from. ``-1`` returns
			the last layer. Defaults to -1.

		Returns
		-------
		torch.Tensor
			Attention weight tensor of shape
			``(batch, nhead, seq_len, seq_len)``, or ``None`` if the
			underlying implementation does not expose weights.
		"""
		encoder_layer = self.transformer.layers[layer]
		try:
			attn_weights = encoder_layer.self_attn(
				self.input_proj(x),
				self.input_proj(x),
				self.input_proj(x),
				need_weights=True,
			)[1]
			return attn_weights
		except (AttributeError, TypeError):
			logger.debug(
				"Could not extract attention weights from layer %d directly.", layer
			)
			return torch.empty(0)

	def get_model_info(self) -> dict:
		"""Return a summary of the model configuration."""
		return {
			"model_type": "TemporalTransformerModel",
			"state_dim": self.state_dim,
			"d_model": self.d_model,
			"nhead": self.nhead,
			"num_layers": self.num_layers,
			"total_params": sum(p.numel() for p in self.parameters()),
			"trainable_params": sum(p.numel() for p in self.parameters() if p.requires_grad),
		}
