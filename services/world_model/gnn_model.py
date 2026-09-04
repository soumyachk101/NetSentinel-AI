"""GNN-based dynamics model for NetSentinel AI.

Implements ``GNNDynamicsModel`` using PyTorch Geometric. The model
constructs a bipartite host-flow graph from traffic data, applies
GAT convolution layers for message passing, and conditions a temporal
LSTM on the evolving node embeddings to predict future states.
"""

from __future__ import annotations

import logging
from typing import Optional, Tuple

import torch
import torch.nn as nn
import pandas as pd
from torch_geometric.data import Data
from torch_geometric.nn import GATConv, global_mean_pool

logger = logging.getLogger(__name__)


class GNNDynamicsModel(nn.Module):
	"""Graph Neural Network dynamics model for host-flow traffic data.

	Constructs a bipartite graph where one node set represents hosts
	(IP addresses) and the other represents flows. GATConv layers
	propagate information across the graph, and an LSTM over the
	temporal sequence of node embeddings learns the dynamics.

	Parameters
	----------
	node_dim : int
		Dimensionality of initial node features. Defaults to 32.
	edge_dim : int
		Dimensionality of edge features. Defaults to 8.
	hidden_dim : int
		Hidden dimension for GAT and LSTM layers. Defaults to 128.
	num_gat_layers : int
		Number of GATConv layers. Defaults to 2.
	lstm_layers : int
		Number of LSTM layers for temporal modelling. Defaults to 1.
	dropout : float
		Dropout probability. Defaults to 0.1.
	"""

	def __init__(
		self,
		node_dim: int = 32,
		edge_dim: int = 8,
		hidden_dim: int = 128,
		num_gat_layers: int = 2,
		lstm_layers: int = 1,
		dropout: float = 0.1,
	) -> None:
		super().__init__()
		if num_gat_layers < 1:
			raise ValueError("num_gat_layers must be >= 1.")

		self.node_dim = node_dim
		self.edge_dim = edge_dim
		self.hidden_dim = hidden_dim
		self.num_gat_layers = num_gat_layers
		self.lstm_layers = lstm_layers
		self.dropout = dropout

		self.gat_layers = nn.ModuleList()
		self.gat_layers.append(
			GATConv(node_dim, hidden_dim, edge_dim=edge_dim, dropout=dropout)
		)
		for _ in range(num_gat_layers - 1):
			self.gat_layers.append(
				GATConv(hidden_dim, hidden_dim, edge_dim=edge_dim, dropout=dropout)
			)

		self.lstm = nn.LSTM(
			input_size=hidden_dim,
			hidden_size=hidden_dim,
			num_layers=lstm_layers,
			batch_first=True,
			dropout=dropout if lstm_layers > 1 else 0.0,
		)
		self.fc = nn.Linear(hidden_dim, node_dim)
		self.relu = nn.ReLU()

		logger.debug(
			"GNNDynamicsModel initialised: node_dim=%d, edge_dim=%d, "
			"hidden_dim=%d, num_gat_layers=%d.",
			node_dim, edge_dim, hidden_dim, num_gat_layers,
		)

	def forward(
		self,
		data: Data,
		hidden: Optional[Tuple[torch.Tensor, torch.Tensor]] = None,
	) -> torch.Tensor:
		"""Run a forward pass over the graph data.

		Parameters
		----------
		data : torch_geometric.data.Data
			PyG Data object with attributes: ``x``, ``edge_index``,
			``edge_attr``, and ``batch``.
		hidden : tuple, optional
			Optional LSTM initial hidden state ``(h_0, c_0)``.

		Returns
		-------
		torch.Tensor
			Updated node embeddings of shape ``(num_nodes, node_dim)``.
		"""
		x, edge_index, edge_attr = data.x, data.edge_index, data.edge_attr

		if edge_attr is None:
			edge_attr = torch.ones(
				edge_index.size(1), self.edge_dim, device=x.device
			)

		for i, gat in enumerate(self.gat_layers):
			x = self.relu(gat(x, edge_index, edge_attr))
			if i < len(self.gat_layers) - 1:
				x = nn.functional.dropout(x, p=self.dropout, training=self.training)

		graph_emb = global_mean_pool(x, data.batch)
		lstm_out, _ = self.lstm(graph_emb.unsqueeze(1), hidden)
		output = self.fc(lstm_out.squeeze(1))

		num_nodes = x.size(0)
		return output[data.batch[:num_nodes]]

	def build_graph(self, features_df: "pd.DataFrame") -> Data:
		"""Construct a PyG Data object from a feature DataFrame.

		Parameters
		----------
		features_df : pd.DataFrame
			Merged feature DataFrame with at least ``src_ip``, ``dst_ip``,
			``total_fwd_bytes``, and ``total_bwd_bytes`` columns.

		Returns
		-------
		torch_geometric.data.Data
			PyG Data object ready for model input.
		"""
		if not isinstance(features_df, pd.DataFrame):
			raise TypeError("features_df must be a pandas DataFrame.")

		if features_df.empty:
			raise ValueError("Cannot build graph from empty DataFrame.")

		src_ips = features_df["src_ip"].astype(str).tolist()
		dst_ips = features_df["dst_ip"].astype(str).tolist()

		unique_src = list(dict.fromkeys(src_ips))
		unique_dst = list(dict.fromkeys(dst_ips))

		src_to_idx = {ip: i for i, ip in enumerate(unique_src)}
		dst_offset = len(unique_src)
		dst_to_idx = {ip: dst_offset + i for i, ip in enumerate(unique_dst)}
		n_nodes = len(unique_src) + len(unique_dst)

		edge_list = []
		edge_attr_list = []
		node_features_list = []

		for _, row in features_df.iterrows():
			src = str(row["src_ip"])
			dst = str(row["dst_ip"])
			src_idx = src_to_idx.get(src, 0)
			dst_idx = dst_to_idx.get(dst, dst_offset)

			edge_list.append([src_idx, dst_idx])
			total_bytes = float(row.get("total_fwd_bytes", 0)) + float(
				row.get("total_bwd_bytes", 0)
			)
			edge_attr_list.append(
				[
					total_bytes / max(total_bytes, 1.0),
					float(row.get("flow_duration", 1.0)),
					float(row.get("flow_packets_per_sec", 0.0)),
					float(row.get("port_scan_score", 0.0)),
					float(row.get("mean_ttl", 64.0)),
					float(row.get("payload_entropy", 0.0)),
					float(row.get("flag_syn_count", 0)),
					float(row.get("flag_rst_count", 0)),
				]
			)

		for ip in unique_src:
			ip_rows = features_df[features_df["src_ip"].astype(str) == ip]
			node_features_list.append(
				[
					1.0,
					float(ip_rows["total_fwd_bytes"].sum()),
					float(ip_rows["total_fwd_packets"].sum()),
					float(ip_rows["mean_ttl"].mean()) if not ip_rows.empty else 64.0,
					float(ip_rows["port_scan_score"].max()) if not ip_rows.empty else 0.0,
				]
				+ [0.0] * (self.node_dim - 5)
			)

		for ip in unique_dst:
			ip_rows = features_df[features_df["dst_ip"].astype(str) == ip]
			node_features_list.append(
				[
					0.0,
					float(ip_rows["total_bwd_bytes"].sum()),
					float(ip_rows["total_bwd_packets"].sum()),
					float(ip_rows["mean_ttl"].mean()) if not ip_rows.empty else 64.0,
					float(ip_rows["payload_entropy"].mean()) if not ip_rows.empty else 0.0,
				]
				+ [0.0] * (self.node_dim - 5)
			)

		edge_index = torch.tensor(edge_list, dtype=torch.long).t().contiguous()
		edge_attr = torch.tensor(edge_attr_list, dtype=torch.float)
		x = torch.tensor(node_features_list, dtype=torch.float)
		batch = torch.zeros(n_nodes, dtype=torch.long)

		data_obj = Data(x=x, edge_index=edge_index, edge_attr=edge_attr, batch=batch)
		logger.debug(
			"Built graph with %d nodes and %d edges.", n_nodes, edge_index.size(1)
		)
		return data_obj

	def get_model_info(self) -> dict:
		"""Return a summary of the model configuration."""
		return {
			"model_type": "GNNDynamicsModel",
			"node_dim": self.node_dim,
			"edge_dim": self.edge_dim,
			"hidden_dim": self.hidden_dim,
			"num_gat_layers": self.num_gat_layers,
			"lstm_layers": self.lstm_layers,
			"total_params": sum(p.numel() for p in self.parameters()),
			"trainable_params": sum(p.numel() for p in self.parameters() if p.requires_grad),
		}
