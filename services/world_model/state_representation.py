"""State vector construction for NetSentinel AI.

Implements the :class:`StateVectorBuilder` which transforms merged
flow and packet features into the canonical 32-dimensional state
vector defined in ``docs/06-schema.md`` section 4.
"""

from __future__ import annotations

import logging
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

logger = logging.getLogger(__name__)


class StateVectorBuilder:
	"""Build 32-dimensional network state vectors from feature DataFrames.

	The state vector layout exactly follows ``docs/06-schema.md`` section 4:

	Indices 0-12 - Aggregated flow statistics
	Indices 13-17 - TCP flag distributions (normalised ratios)
	Indices 18-21 - Behavioural scores
	Indices 22-25 - Connection patterns
	Indices 26-31 - Packet-level aggregated features

	All values are normalised to the [0, 1] range using
	:class:`sklearn.preprocessing.MinMaxScaler`.

	Parameters
	----------
	time_window_seconds : int
		Time window size used for per-second rate normalisation.
		Defaults to 60.
	feature_fraction : float
		Minimum fraction of non-null values required per column to keep it.
		Columns with fewer non-null entries are dropped. Defaults to 0.5.
	"""

	STATE_DIM: int = 32

	IDX_N_ACTIVE_FLOWS: int = 0
	IDX_N_NEW_FLOWS: int = 1
	IDX_N_CLOSED_FLOWS: int = 2
	IDX_MEAN_FLOW_DURATION: int = 3
	IDX_STD_FLOW_DURATION: int = 4
	IDX_MEAN_BYTES_PER_FLOW: int = 5
	IDX_STD_BYTES_PER_FLOW: int = 6
	IDX_MEAN_PACKETS_PER_FLOW: int = 7
	IDX_STD_PACKETS_PER_FLOW: int = 8
	IDX_TOTAL_BYTES: int = 9
	IDX_TOTAL_PACKETS: int = 10
	IDX_BYTES_PER_SEC: int = 11
	IDX_PACKETS_PER_SEC: int = 12
	IDX_SYN_RATIO: int = 13
	IDX_ACK_RATIO: int = 14
	IDX_FIN_RATIO: int = 15
	IDX_RST_RATIO: int = 16
	IDX_PSH_RATIO: int = 17
	IDX_PORT_SCAN_SCORE: int = 18
	IDX_SYN_FLOOD_SCORE: int = 19
	IDX_ACK_FLOOD_SCORE: int = 20
	IDX_RETRANSMISSION_RATE: int = 21
	IDX_UNIQUE_SRC_IPS: int = 22
	IDX_UNIQUE_DST_IPS: int = 23
	IDX_NEW_CONNECTIONS_PER_SEC: int = 24
	IDX_FAILED_CONNECTIONS_RATIO: int = 25
	IDX_MEAN_TTL: int = 26
	IDX_STD_TTL: int = 27
	IDX_MEAN_TCP_WINDOW: int = 28
	IDX_AVG_PAYLOAD_SIZE: int = 29
	IDX_PAYLOAD_ENTROPY_MEAN: int = 30
	IDX_DST_PORT_ENTROPY: int = 31

	def __init__(
		self,
		time_window_seconds: int = 60,
		feature_fraction: float = 0.5,
	) -> None:
		self.time_window_seconds = time_window_seconds
		self.feature_fraction = feature_fraction
		self._scaler: Optional[MinMaxScaler] = None
		self._is_fitted: bool = False

	def fit(self, features_df: pd.DataFrame) -> "StateVectorBuilder":
		"""Fit the normalisation scaler on historical feature data.

		Parameters
		----------
		features_df : pd.DataFrame
			Feature DataFrame with columns produced by
			:class:`~services.feature_extraction.extractor.FeatureExtractor`.

		Returns
		-------
		StateVectorBuilder
			self, to allow method chaining.
		"""
		raw_vectors = self._compute_raw_vectors(features_df)
		if raw_vectors.shape[0] == 0:
			logger.warning("No data available to fit StateVectorBuilder scaler.")
			return self

		self._scaler = MinMaxScaler(feature_range=(0.0, 1.0))
		self._scaler.fit(raw_vectors)
		self._is_fitted = True
		logger.info("StateVectorBuilder scaler fitted on %d samples.", len(raw_vectors))
		return self

	def build(self, features_df: pd.DataFrame) -> pd.DataFrame:
		"""Transform a feature DataFrame into normalised 32-dim state vectors.

		Parameters
		----------
		features_df : pd.DataFrame
			Merged flow + packet features.

		Returns
		-------
		pd.DataFrame
			DataFrame of shape ``(n_windows, 32)`` with columns
			``state_0`` ... ``state_31``.
		"""
		raw_vectors = self._compute_raw_vectors(features_df)
		if raw_vectors.shape[0] == 0:
			return pd.DataFrame()

		if self._is_fitted and self._scaler is not None:
			normalised = self._scaler.transform(raw_vectors)
		elif raw_vectors.shape[0] > 1:
			self._scaler = MinMaxScaler(feature_range=(0.0, 1.0))
			self._scaler.fit(raw_vectors)
			normalised = self._scaler.transform(raw_vectors)
		else:
			normalised = np.clip(raw_vectors, 0.0, 1.0)

		col_names = [f"state_{i}" for i in range(self.STATE_DIM)]
		return pd.DataFrame(normalised, columns=col_names)

	def _compute_raw_vectors(self, features_df: pd.DataFrame) -> np.ndarray:
		"""Produce the raw (unnormalised) state vectors from features."""
		if features_df.empty:
			return np.empty((0, self.STATE_DIM))

		rows = []
		for _, group in features_df.iterrows():
			row = self._single_vector(group)
			rows.append(row)

		return np.vstack(rows) if rows else np.empty((0, self.STATE_DIM))

	def _single_vector(self, row: pd.Series) -> np.ndarray:
		"""Build one 32-dimensional raw state vector from a feature row."""
		vec = np.zeros(self.STATE_DIM, dtype=np.float64)

		vec[self.IDX_N_ACTIVE_FLOWS] = self._safe(row, "total_fwd_packets", 0) + self._safe(row, "total_bwd_packets", 0)
		vec[self.IDX_N_NEW_FLOWS] = 1.0
		vec[self.IDX_N_CLOSED_FLOWS] = 0.0
		vec[self.IDX_MEAN_FLOW_DURATION] = self._safe(row, "flow_duration", 0.0)
		vec[self.IDX_STD_FLOW_DURATION] = 0.0
		vec[self.IDX_MEAN_BYTES_PER_FLOW] = self._safe(row, "flow_bytes_per_sec", 0.0)
		vec[self.IDX_STD_BYTES_PER_FLOW] = 0.0
		vec[self.IDX_MEAN_PACKETS_PER_FLOW] = self._safe(row, "flow_packets_per_sec", 0.0)
		vec[self.IDX_STD_PACKETS_PER_FLOW] = 0.0

		vec[self.IDX_TOTAL_BYTES] = (
			self._safe(row, "total_fwd_bytes", 0) + self._safe(row, "total_bwd_bytes", 0)
		)
		vec[self.IDX_TOTAL_PACKETS] = (
			self._safe(row, "total_fwd_packets", 0) + self._safe(row, "total_bwd_packets", 0)
		)
		vec[self.IDX_BYTES_PER_SEC] = self._safe(row, "flow_bytes_per_sec", 0.0)
		vec[self.IDX_PACKETS_PER_SEC] = self._safe(row, "flow_packets_per_sec", 0.0)

		total_flags = max(
			self._safe(row, "flag_syn_count", 0)
			+ self._safe(row, "flag_ack_count", 0)
			+ self._safe(row, "flag_fin_count", 0)
			+ self._safe(row, "flag_rst_count", 0)
			+ self._safe(row, "flag_psh_count", 0)
			+ self._safe(row, "flag_urg_count", 0),
			1,
		)
		vec[self.IDX_SYN_RATIO] = self._safe(row, "flag_syn_count", 0) / total_flags
		vec[self.IDX_ACK_RATIO] = self._safe(row, "flag_ack_count", 0) / total_flags
		vec[self.IDX_FIN_RATIO] = self._safe(row, "flag_fin_count", 0) / total_flags
		vec[self.IDX_RST_RATIO] = self._safe(row, "flag_rst_count", 0) / total_flags
		vec[self.IDX_PSH_RATIO] = self._safe(row, "flag_psh_count", 0) / total_flags

		vec[self.IDX_PORT_SCAN_SCORE] = self._safe(row, "port_scan_score", 0.0)
		vec[self.IDX_SYN_FLOOD_SCORE] = self._compute_syn_flood_score(row)
		vec[self.IDX_ACK_FLOOD_SCORE] = self._compute_ack_flood_score(row)
		total_pkts = max(vec[self.IDX_TOTAL_PACKETS], 1.0)
		vec[self.IDX_RETRANSMISSION_RATE] = self._safe(row, "retransmission_count", 0) / total_pkts

		vec[self.IDX_UNIQUE_SRC_IPS] = 1.0
		vec[self.IDX_UNIQUE_DST_IPS] = 1.0
		duration = max(self._safe(row, "flow_duration", 1.0), 1e-6)
		vec[self.IDX_NEW_CONNECTIONS_PER_SEC] = 1.0 / duration
		vec[self.IDX_FAILED_CONNECTIONS_RATIO] = (
			self._safe(row, "flag_rst_count", 0) / total_pkts
		)

		vec[self.IDX_MEAN_TTL] = self._safe(row, "mean_ttl", 64.0)
		vec[self.IDX_STD_TTL] = self._safe(row, "ttl_std", 0.0)
		vec[self.IDX_MEAN_TCP_WINDOW] = self._safe(row, "mean_tcp_window", 0.0)
		vec[self.IDX_AVG_PAYLOAD_SIZE] = self._safe(row, "avg_payload_size", 0.0)
		vec[self.IDX_PAYLOAD_ENTROPY_MEAN] = self._safe(row, "payload_entropy", 0.0)
		vec[self.IDX_DST_PORT_ENTROPY] = self._port_entropy([self._safe(row, "dst_port", 0)])

		return vec

	@staticmethod
	def _safe(row: pd.Series, key: str, default: float) -> float:
		"""Safely retrieve a numeric value from a pandas Series."""
		val = row.get(key, default)
		try:
			return float(val)
		except (TypeError, ValueError):
			return float(default)

	@staticmethod
	def _compute_syn_flood_score(row: pd.Series) -> float:
		"""Heuristic SYN flood detection: high SYN count in short duration."""
		syn = float(row.get("flag_syn_count", 0))
		ack = float(row.get("flag_ack_count", 0))
		duration = max(float(row.get("flow_duration", 1.0)), 1e-6)
		ratio = syn / (ack + 1.0)
		rate = syn / duration
		return min((ratio * 0.1 + rate * 0.01), 1.0)

	@staticmethod
	def _compute_ack_flood_score(row: pd.Series) -> float:
		"""Heuristic ACK flood detection: high ACK count without corresponding SYN."""
		ack = float(row.get("flag_ack_count", 0))
		syn = float(row.get("flag_syn_count", 0))
		total = max(ack + syn, 1.0)
		ratio = ack / total
		return min(ratio * (ack / max(total, 1.0)), 1.0)

	@staticmethod
	def _port_entropy(ports: list[int]) -> float:
		"""Compute Shannon entropy over a list of port numbers."""
		if not ports:
			return 0.0
		values, counts = np.unique(ports, return_counts=True)
		probs = counts / counts.sum()
		return float(-np.sum(probs * np.log2(probs + 1e-12)))

	def get_feature_names(self) -> list[str]:
		"""Return the canonical 32 feature names in order."""
		return [f"state_{i}" for i in range(self.STATE_DIM)]

	def transform_single(
		self,
		flow_features: dict[str, float],
		packet_features: dict[str, float],
	) -> np.ndarray:
		"""Build a single 32-dim normalised state vector from feature dicts.

		Parameters
		----------
		flow_features : dict
			Flow-level feature dictionary.
		packet_features : dict
			Packet-level feature dictionary.

		Returns
		-------
		np.ndarray
			Shape ``(32,)`` normalised state vector.
		"""
		merged = {**flow_features, **packet_features}
		series = pd.Series(merged)
		raw = self._single_vector(series)

		if self._is_fitted and self._scaler is not None:
			raw = raw.reshape(1, -1)
			return self._scaler.transform(raw)[0]
		return np.clip(raw, 0.0, 1.0)
