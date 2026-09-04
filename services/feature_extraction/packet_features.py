"""Packet-level feature extraction for network traffic.

Extracts 15 packet-level features from parsed packets including TTL
analysis, TCP window statistics, fragmentation detection, payload
characterisation, and behavioural signatures such as retransmissions
and port-scan scoring.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from typing import Any

import numpy as np
import pandas as pd
from scapy.layers.inet import IP, TCP, UDP
from scapy.layers.inet6 import IPv6
from scapy.packets.packet import Packet

logger = logging.getLogger(__name__)


class PacketFeatureExtractor:
	"""Extract packet-level features from a list of Scapy packets.

	Features correspond to the ``packet_features`` schema in
	``docs/06-schema.md`` section 3.

	Parameters
	----------
	time_window_seconds : int
		Aggregation window size in seconds. Defaults to 60.
	"""

	FEATURE_COLUMNS: list[str] = [
		"flow_id_hash",
		"ttl_mean", "ttl_std", "ttl_min", "ttl_max",
		"tcp_window_mean", "tcp_window_std",
		"fragment_count", "fragment_flag_set",
		"avg_payload_size", "payload_size_std", "payload_size_max",
		"payload_entropy",
		"retransmission_count", "duplicate_ack_count",
		"port_scan_score",
	]

	def __init__(self, time_window_seconds: int = 60) -> None:
		self.time_window_seconds = time_window_seconds
		self._groups: dict[int, dict[str, Any]] = {}
		self._sig_cache: dict[int, dict[int, list[int]]] = {}

	def extract(self, packets: list[Packet]) -> pd.DataFrame:
		"""Extract packet features from a list of Scapy packets.

		Parameters
		----------
		packets : list[Packet]
			List of Scapy packet objects.

		Returns
		-------
		pd.DataFrame
			DataFrame with one row per flow group and columns defined by
			:attr:`FEATURE_COLUMNS`.
		"""
		if not packets:
			logger.warning("Empty packet list provided to PacketFeatureExtractor.")
			return pd.DataFrame(columns=self.FEATURE_COLUMNS)

		logger.info("Extracting packet features from %d packets.", len(packets))
		self._process_packets(packets)
		records = [self._group_to_dict(g) for g in self._groups.values()]
		df = pd.DataFrame(records, columns=self.FEATURE_COLUMNS)
		logger.info("Extracted packet features for %d flow groups.", len(df))
		return df

	def _flow_key(self, pkt: Packet) -> tuple:
		"""Compute a flow identification tuple from a packet."""
		if pkt.haslayer(IP):
			ip = pkt[IP]
		elif pkt.haslayer(IPv6):
			ip = pkt[IPv6]
		else:
			return ()

		proto = ip.proto
		sport = 0
		dport = 0

		if pkt.haslayer(TCP):
			sport = int(pkt[TCP].sport)
			dport = int(pkt[TCP].dport)
		elif pkt.haslayer(UDP):
			sport = int(pkt[UDP].sport)
			dport = int(pkt[UDP].dport)

		return (
			str(ip.src),
			str(ip.dst),
			sport,
			dport,
			proto,
		)

	def _process_packets(self, packets: list[Packet]) -> None:
		"""Bucket packets into flow groups and compute features."""
		window_start: float | None = None
		window_end: float | None = None

		for pkt in packets:
			if not (pkt.haslayer(IP) or pkt.haslayer(IPv6)):
				continue

			ts = float(pkt.time)
			if window_start is None:
				window_start = ts
				window_end = ts + self.time_window_seconds
			elif ts > window_end:
				self._groups.clear()
				self._sig_cache.clear()
				window_start = ts
				window_end = ts + self.time_window_seconds

			key = self._flow_key(pkt)
			if not key:
				continue

			h = hash(key)
			if h not in self._groups:
				self._groups[h] = {
					"flow_id_hash": h,
					"ttl_values": [],
					"tcp_window_values": [],
					"fragment_count": 0,
					"fragment_flag_set": False,
					"payload_sizes": [],
					"retransmission_count": 0,
					"duplicate_ack_count": 0,
					"port_scan_score": 0.0,
					"fwd_packets": 0,
				}
			if h not in self._sig_cache:
				self._sig_cache[h] = defaultdict(list)

			group = self._groups[h]
			group["fwd_packets"] += 1
			self._update_group(group, pkt, ts, h)

	def _update_group(self, group: dict[str, Any], pkt: Packet, ts: float, h: int) -> None:
		"""Update a flow group with a single packet's data."""
		if pkt.haslayer(IP):
			ip = pkt[IP]
			ttl = int(ip.ttl)
			frag = int(ip.frag) if hasattr(ip, "frag") else 0
			payload = bytes(ip.payload) if ip.payload else b""
			group["fragment_flag_set"] = group["fragment_flag_set"] or bool(ip.flags.MF)
			group["fragment_count"] += frag
		else:
			ttl = 64
			payload = b""

		group["ttl_values"].append(ttl)
		group["payload_sizes"].append(len(payload))

		if pkt.haslayer(TCP):
			group["tcp_window_values"].append(int(pkt[TCP].window))

		if payload:
			sig = hash(payload[: min(64, len(payload))])
			seen = self._sig_cache[h]
			if sig in seen:
				group["retransmission_count"] += 1
			else:
				seen[sig].append(1)

		if pkt.haslayer(TCP) and bool(pkt[TCP].flags.A):
			ack_val = int(pkt[TCP].ack)
			if "last_ack" in group["last_ack"] == ack_val:
				group["duplicate_ack_count"] += 1
			group["last_ack"] = ack_val

		group["port_scan_score"] = self._port_scan_score(group["fwd_packets"])

	def _group_to_dict(self, group: dict[str, Any]) -> dict[str, Any]:
		"""Convert a flow group dictionary to a feature row."""
		ttl_vals = group["ttl_values"]
		win_vals = group["tcp_window_values"]
		payload_sizes = group["payload_sizes"]

		return {
			"flow_id_hash": group["flow_id_hash"],
			"ttl_mean": float(np.mean(ttl_vals)) if ttl_vals else 64.0,
			"ttl_std": float(np.std(ttl_vals)) if len(ttl_vals) > 1 else 0.0,
			"ttl_min": int(np.min(ttl_vals)) if ttl_vals else 64,
			"ttl_max": int(np.max(ttl_vals)) if ttl_vals else 64,
			"tcp_window_mean": float(np.mean(win_vals)) if win_vals else 0.0,
			"tcp_window_std": float(np.std(win_vals)) if len(win_vals) > 1 else 0.0,
			"fragment_count": group["fragment_count"],
			"fragment_flag_set": group["fragment_flag_set"],
			"avg_payload_size": float(np.mean(payload_sizes)) if payload_sizes else 0.0,
			"payload_size_std": float(np.std(payload_sizes)) if len(payload_sizes) > 1 else 0.0,
			"payload_size_max": int(np.max(payload_sizes)) if payload_sizes else 0,
			"payload_entropy": self._shannon_entropy(payload_sizes),
			"retransmission_count": group["retransmission_count"],
			"duplicate_ack_count": group["duplicate_ack_count"],
			"port_scan_score": group["port_scan_score"],
		}

	@staticmethod
	def _shannon_entropy(sizes: list[int]) -> float:
		"""Compute Shannon entropy of a list of payload sizes."""
		if not sizes:
			return 0.0
		values, counts = np.unique(sizes, return_counts=True)
		probs = counts / counts.sum()
		return float(-np.sum(probs * np.log2(probs + 1e-12)))

	@staticmethod
	def _port_scan_score(fwd_packets: int) -> float:
		"""Return a normalised port-scan score based on packet volume."""
		return min(fwd_packets / 50.0, 1.0)
