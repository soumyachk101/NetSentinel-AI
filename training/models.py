"""
NetSentinel AI - Model Architectures
World Models for Network Attack Forecasting
"""
import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GATConv, global_mean_pool
from torch_geometric.data import Data


class PositionalEncoding(nn.Module):
	"""Sinusoidal positional encoding for transformer sequences."""

	def __init__(self, d_model, max_len=5000, dropout=0.1):
		super().__init__()
		self.dropout = nn.Dropout(p=dropout)
		pe = torch.zeros(max_len, d_model)
		position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
		div_term = torch.exp(
			torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model)
		)
		pe[:, 0::2] = torch.sin(position * div_term)
		pe[:, 1::2] = torch.cos(position * div_term)
		pe = pe.unsqueeze(0) # [1, max_len, d_model]
		self.register_buffer('pe', pe)

	def forward(self, x):
		"""x: [batch, seq_len, d_model]"""
		x = x + self.pe[:, :x.size(1)]
		return self.dropout(x)


class LSTMDynamicsModel(nn.Module):
	"""
	LSTM-based World Model.
	Learns P(S_{t+1} | S_{t-seq_len+1}, ..., S_t)
	"""

	def __init__(self, state_dim=32, hidden_dim=128, num_layers=2, dropout=0.2):
		super().__init__()
		self.state_dim = state_dim
		self.hidden_dim = hidden_dim
		self.num_layers = num_layers
		self.lstm = nn.LSTM(
			state_dim, hidden_dim, num_layers,
			batch_first=True, dropout=dropout if num_layers > 1 else 0.0
		)
		self.fc = nn.Linear(hidden_dim, state_dim)

	def forward(self, x):
		"""Predict next state. x: [batch, seq_len, state_dim] -> [batch, state_dim]"""
		lstm_out, _ = self.lstm(x)
		return self.fc(lstm_out[:, -1, :])

	def simulate(self, initial_state, k=5):
		"""K-step forward simulation autoregressively. Returns [k+1, state_dim]."""
		self.eval()
		states = [initial_state.detach().clone()]
		for _ in range(k):
			seq = torch.stack(states).unsqueeze(0) # [1, len, state_dim]
			with torch.no_grad():
				next_state = self.forward(seq)
			states.append(next_state.squeeze(0))
		return torch.stack(states)


class TemporalTransformerModel(nn.Module):
	"""
	Causal Transformer World Model.
	Learns P(S_{t+1} | S_{<=t}) via causal self-attention.
	"""

	def __init__(self, state_dim=32, d_model=256, nhead=8,
				 num_layers=4, dim_feedforward=512, dropout=0.1, max_len=500):
		super().__init__()
		self.state_dim = state_dim
		self.d_model = d_model
		self.input_proj = nn.Linear(state_dim, d_model)
		self.pos_encoder = PositionalEncoding(d_model, max_len, dropout)

		encoder_layer = nn.TransformerEncoderLayer(
			d_model=d_model, nhead=nhead,
			dim_feedforward=dim_feedforward, dropout=dropout,
			batch_first=True, activation='gelu'
		)
		self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
		self.output_proj = nn.Linear(d_model, state_dim)
		self._init_weights()

	def _init_weights(self):
		for name, p in self.named_parameters():
			if p.dim() > 1:
				nn.init.xavier_uniform_(p)

	def forward(self, x):
		"""Predict next state. x: [batch, seq_len, state_dim] -> [batch, state_dim]"""
		x = self.input_proj(x)
		x = self.pos_encoder(x)
		causal_mask = nn.Transformer.generate_square_subsequent_mask(
			x.size(1), device=x.device
		)
		h = self.transformer(x, mask=causal_mask)
		return self.output_proj(h[:, -1, :])

	def simulate(self, initial_sequence, k=5):
		"""K-step autoregressive simulation. initial_sequence: [seq_len, state_dim]."""
		self.eval()
		seq = initial_sequence.detach().clone()
		states = [seq[-1].clone()]
		for _ in range(k):
			input_seq = seq.unsqueeze(0) # [1, T, state_dim]
			with torch.no_grad():
				next_state = self.forward(input_seq).squeeze(0)
			seq = torch.cat([seq[1:], next_state.unsqueeze(0)], dim=0)
			states.append(next_state)
		return torch.stack(states)


class GNNDynamicsModel(nn.Module):
	"""
	Graph Neural Network World Model (TGAT-inspired).
	Works on temporal graph built from state vectors.
	"""

	def __init__(self, node_dim=32, hidden_dim=128,
				 num_gat_layers=2, edge_dim=8, lstm_hidden=128,
				 dropout=0.2):
		super().__init__()
		self.node_dim = node_dim
		self.hidden_dim = hidden_dim

		self.gat_layers = nn.ModuleList()
		in_channels = node_dim
		for i in range(num_gat_layers):
			out_channels = hidden_dim
			self.gat_layers.append(
				GATConv(in_channels, out_channels, heads=4, concat=False,
						edge_dim=edge_dim if i == 0 else hidden_dim,
						dropout=dropout)
			)
			in_channels = out_channels

		self.temporal_lstm = nn.LSTM(
			hidden_dim, lstm_hidden, batch_first=True, dropout=dropout
		)
		self.fc = nn.Linear(lstm_hidden, node_dim)
		self.dropout = nn.Dropout(dropout)

	def build_graph(self, state_vectors, flows_df=None):
		"""Build a temporal graph from state vectors. state_vectors: [num_windows, state_dim]"""
		num_nodes = state_vectors.size(0)
		x = state_vectors

		if num_nodes < 2:
			edge_index = torch.zeros((2, 0), dtype=torch.long, device=state_vectors.device)
			edge_attr = torch.zeros((0, 8), device=state_vectors.device)
		else:
			row = torch.arange(num_nodes - 1, device=state_vectors.device)
			col = torch.arange(1, num_nodes, device=state_vectors.device)
			edge_index = torch.stack([
				torch.cat([row, col]), torch.cat([col, row])
			])
			time_deltas = torch.ones(edge_index.size(1), device=state_vectors.device) * 0.5
			edge_attr = torch.stack([
				time_deltas,
				torch.zeros_like(time_deltas),
				torch.zeros_like(time_deltas),
				torch.ones_like(time_deltas) * 0.5,
				torch.zeros_like(time_deltas),
				torch.zeros_like(time_deltas),
				torch.ones_like(time_deltas) * 0.5,
				torch.zeros_like(time_deltas),
			], dim=-1)

		return Data(x=x, edge_index=edge_index, edge_attr=edge_attr)

	def forward(self, x, edge_index, edge_attr=None, batch=None):
		"""GAT forward pass. x: [num_nodes, node_dim] -> [num_nodes, node_dim]"""
		h = x
		for i, gat in enumerate(self.gat_layers):
			if edge_attr is not None:
				h = gat(h, edge_index, edge_attr=edge_attr)
			else:
				h = gat(h, edge_index)
			h = F.elu(h)
			h = self.dropout(h)

		if batch is not None:
			h = global_mean_pool(h, batch)
		return self.fc(h)

	def simulate(self, initial_sequence, k=5):
		"""K-step simulation. initial_sequence: [seq_len, state_dim] -> [k+1, state_dim]."""
		self.eval()
		seq = initial_sequence.detach().clone()
		states = [seq[-1].clone()]

		for _ in range(k):
			graph = self.build_graph(seq)
			with torch.no_grad():
				next_state = self.forward(graph.x, graph.edge_index, graph.edge_attr)
				next_state = next_state.mean(dim=0, keepdim=True)
			seq = torch.cat([seq[1:], next_state], dim=0)
			states.append(next_state.squeeze(0))
		return torch.stack(states)


class MITREStageClassifier(nn.Module):
	"""
	6-class MITRE ATT&CK stage classifier.
	Stages: Normal, Reconnaissance, Initial Access,
	Lateral Movement, Command & Control, Exfiltration
	"""

	STAGE_NAMES = [
		'Normal', 'Reconnaissance', 'Initial Access',
		'Lateral Movement', 'Command & Control', 'Exfiltration'
	]

	def __init__(self, state_dim=32, num_classes=6, hidden_dim=128, dropout=0.3):
		super().__init__()
		self.fc1 = nn.Linear(state_dim, hidden_dim)
		self.fc2 = nn.Linear(hidden_dim, hidden_dim // 2)
		self.fc3 = nn.Linear(hidden_dim // 2, num_classes)
		self.dropout = nn.Dropout(dropout)
		self.layer_norm = nn.LayerNorm(state_dim)

	def forward(self, x):
		x = self.layer_norm(x)
		x = F.relu(self.fc1(x))
		x = self.dropout(x)
		x = F.relu(self.fc2(x))
		x = self.dropout(x)
		return self.fc3(x)

	@classmethod
	def get_stage_names(cls):
		return cls.STAGE_NAMES
