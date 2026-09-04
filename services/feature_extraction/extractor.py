"""Main feature extraction orchestration for NetSentinel AI.

The :class:`FeatureExtractor` ties together :class:`FlowFeatureExtractor`
and :class:`PacketFeatureExtractor`, producing a unified pandas DataFrame
containing all flow-level and packet-level features ready for
downstream state-vector construction.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Union

import pandas as pd
from scapy.all import IP, TCP, UDP, rdpcap

from services.feature_extraction.flow_features import FlowFeatureExtractor
from services.feature_extraction.packet_features import PacketFeatureExtractor

logger = logging.getLogger(__name__)


class FeatureExtractor:
	"""Orchestrate feature extraction from PCAP or CSV traffic data.

	This class aggregates packets into flows, extracts flow-level features
	(31 features) and packet-level features (15 features), merges them into
	a single DataFrame, and delegates to
	:class:`~services.world_model.state_representation.StateVectorBuilder`
	to produce the final 32-dimensional state vectors.

	Parameters
	----------
	time_window_seconds : int
		Duration of each time window in seconds. Flows and packet features
		are aggregated within this window. Defaults to 60.
	output_dir : str or Path, optional
		Directory where intermediate CSV files are written. Defaults to
		``/tmp/netsentinel``.
	"""

	def __init__(
		self,
		time_window_seconds: int = 60,
		output_dir: Union[str, Path] = "/tmp/netsentinel",
	) -> None:
		self.time_window_seconds = time_window_seconds
		self.output_dir = Path(output_dir)
		self.output_dir.mkdir(parents=True, exist_ok=True)

		self.flow_extractor = FlowFeatureExtractor(
			time_window_seconds=time_window_seconds
		)
		self.packet_extractor = PacketFeatureExtractor(
			time_window_seconds=time_window_seconds
		)

	def extract_from_pcap(self, pcap_path: Union[str, Path]) -> pd.DataFrame:
		"""Extract features from a PCAP file.

		Parameters
		----------
		pcap_path : str or Path
			Path to the ``.pcap`` or ``.pcapng`` file to analyse.

		Returns
		-------
		pd.DataFrame
			Merged DataFrame containing flow-level and packet-level features.
		"""
		pcap_path = Path(pcap_path)
		if not pcap_path.exists():
			raise FileNotFoundError(f"PCAP file not found: {pcap_path}")

		logger.info("Reading PCAP file: %s", pcap_path)
		try:
			packets = rdpcap(str(pcap_path))
		except Exception as exc:
			logger.error("Failed to read PCAP file %s: %s", pcap_path, exc)
			raise

		if not packets:
			logger.warning("PCAP file %s contains no packets.", pcap_path)
			return pd.DataFrame()

		logger.info("Loaded %d packets from %s.", len(packets), pcap_path)
		return self._process_packets(packets)

	def extract_from_csv(self, csv_path: Union[str, Path]) -> pd.DataFrame:
		"""Extract features from a pre-generated flow CSV.

		Parameters
		----------
		csv_path : str or Path
			Path to the flow CSV file.

		Returns
		-------
		pd.DataFrame
			DataFrame with flow features read from the CSV.
		"""
		csv_path = Path(csv_path)
		if not csv_path.exists():
			raise FileNotFoundError(f"CSV file not found: {csv_path}")

		logger.info("Reading flow CSV: %s", csv_path)
		df = pd.read_csv(str(csv_path))
		logger.info("Loaded %d flow records from CSV.", len(df))
		return df

	def extract(self, source: Union[str, Path]) -> pd.DataFrame:
		"""Extract features from a PCAP file or flow CSV.

		Parameters
		----------
		source : str or Path
			Path to a ``.pcap``, ``.pcapng``, or ``.csv`` file.

		Returns
		-------
		pd.DataFrame
			Merged feature DataFrame.
		"""
		source = Path(source)
		suffix = source.suffix.lower()

		if suffix in (".pcap", ".pcapng"):
			return self.extract_from_pcap(source)
		elif suffix == ".csv":
			return self.extract_from_csv(source)
		else:
			raise ValueError(
				f"Unsupported file extension '{suffix}'. "
				"Expected .pcap, .pcapng, or .csv."
			)

	def _process_packets(self, packets: list) -> pd.DataFrame:
		"""Run flow and packet extraction then merge the results."""
		logger.info("Running flow feature extraction.")
		flow_df = self.flow_extractor.extract(packets)

		logger.info("Running packet feature extraction.")
		packet_df = self.packet_extractor.extract(packets)

		if flow_df.empty:
			logger.warning("Flow extraction returned an empty DataFrame.")
			return flow_df

		if packet_df.empty:
			logger.warning("Packet extraction returned an empty DataFrame.")
			return flow_df

		logger.info("Merging flow and packet features.")
		merged = self._merge_features(flow_df, packet_df)
		logger.info(
			"Merged feature DataFrame has %d rows and %d columns.",
			len(merged), len(merged.columns),
		)

		out_path = self.output_dir / "features_merged.csv"
		merged.to_csv(out_path, index=False)
		logger.debug("Merged features written to %s.", out_path)

		return merged

	def _aggregate_flows(self, packets: list) -> dict:
		"""Aggregate raw packets into flow buckets."""
		self.flow_extractor.extract(packets)
		return getattr(self.flow_extractor, "_flows", {})

	def _extract_flow_features(self, flows: dict) -> pd.DataFrame:
		"""Convert flow records into a DataFrame."""
		records = [
			self.flow_extractor._flow_to_dict(flow) for flow in flows.values()
		]
		return pd.DataFrame(records, columns=self.flow_extractor.FEATURE_COLUMNS)

	def _extract_packet_features(self, packets: list) -> pd.DataFrame:
		"""Extract packet-level features."""
		return self.packet_extractor.extract(packets)

	def _merge_features(
		self,
		flow_df: pd.DataFrame,
		packet_df: pd.DataFrame,
	) -> pd.DataFrame:
		"""Merge flow-level and packet-level feature DataFrames."""
		if "flow_id_hash" in flow_df.columns and "flow_id_hash" in packet_df.columns:
			merged = pd.merge(
				flow_df,
				packet_df,
				on="flow_id_hash",
				how="outer",
				suffixes=("", "_pkt"),
			)
			if "flow_id_hash_pkt" in merged.columns:
				merged = merged.drop(columns=["flow_id_hash_pkt"])
			return merged

		min_rows = min(len(flow_df), len(packet_df))
		if min_rows == 0:
			return flow_df if not flow_df.empty else packet_df

		flow_subset = flow_df.iloc[:min_rows].reset_index(drop=True)
		packet_subset = packet_df.iloc[:min_rows].reset_index(drop=True)
		return pd.concat([flow_subset, packet_subset], axis=1)

	def _build_state_vectors(self, features_df: pd.DataFrame) -> pd.DataFrame:
		"""Delegate to StateVectorBuilder for 32-dim vector construction."""
		try:
			from services.world_model.state_representation import StateVectorBuilder
			builder = StateVectorBuilder()
			return builder.build(features_df)
		except ImportError as exc:
			logger.error("Could not import StateVectorBuilder: %s", exc)
			raise
