"""Flow-level feature extraction for network traffic.

Extracts 31 flow-level features from parsed PCAP packets, including
identification fields, throughput metrics, inter-arrival time statistics,
and TCP flag distributions.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd
from scapy.layers.inet import IP, TCP, UDP
from scapy.packets.packet import Packet

logger = logging.getLogger(__name__)


@dataclass
class FlowRecord:
	"""In-memory representation of a single network flow."""

	src_ip: str = ""
	dst_ip: str = ""
	src_port: int = 0
	dst_port: int = 0
	protocol: int = 0
	flow_duration: float = 0.0

	total_fwd_packets: int = 0
	total_bwd_packets: int = 0
	total_fwd_bytes: int = 0
	total_bwd_bytes: int = 0

	fwd_iats: list[float] = field(default_factory=list)
	bwd_iats: list[float] = field(default_factory=list)
	last_fwd_ts: float | None = None
	last_bwd_ts: float | None = None

	flag_syn_count: int = 0
	flag_ack_count: int = 0
	flag_fin_count: int = 0
	flag_rst_count: int = 0
	flag_psh_count: int = 0
	flag_urg_count: int = 0

	ttl_values: list[int] = field(default_factory=list)
	tcp_window_values: list[int] = field(default_factory=list)
	payload_sizes: list[int] = field(default_factory=list)
	retransmission_count: int = 0
	duplicate_ack_count: int = 0

	start_time: float = 0.0
	end_time: float = 0.0
	active_count: int = 0


class FlowFeatureExtractor:
	"""Extract 31 flow-level features from a collection of Scapy packets.

	Features correspond to the ``flow_records`` schema in
	``docs/06-schema.md`` section 2.

	Parameters
	----------
	time_window_seconds : int
		Duration of the aggregation window in seconds. Defaults to 60.
	"""

	FEATURE_COLUMNS: list[str] = [
		"src_ip", "dst_ip", "src_port", "dst_port", "protocol",
		"flow_duration",
		"total_fwd_packets", "total_bwd_packets",
		"total_fwd_bytes", "total_bwd_bytes",
		"flow_bytes_per_sec", "flow_packets_per_sec",
		"fwd_iat_mean", "fwd_iat_std", "fwd_iat_max", "fwd_iat_min",
		"bwd_iat_mean", "bwd_iat_std",
		"flag_syn_count", "flag_ack_count", "flag_fin_count",
		"flag_rst_count", "flag_psh_count", "flag_urg_count",
		"fwd_avg_bytes_per_pkt", "bwd_avg_bytes_per_pkt",
		"active_mean", "idle_mean",
		"port_scan_score",
		"mean_ttl", "mean_tcp_window", "payload_entropy",
	]

	def __init__(self, time_window_seconds: int = 60) -> None:
		self.time_window_seconds = time_window_seconds
		self._flows: dict[tuple, FlowRecord] = {}

	def extract(self, packets: list[Packet]) -> pd.DataFrame:
		"""Extract flow features from a list of Scapy packets.

		Parameters
		----------
		packets : list[Packet]
			List of Scapy packet objects.

		Returns
		-------
		pd.DataFrame
			DataFrame with one row per flow and columns defined by
			:attr:`FEATURE_COLUMNS`.
		"""
		if not packets:
			logger.warning("Empty packet list provided to FlowFeatureExtractor.")
			return pd.DataFrame(columns=self.FEATURE_COLUMNS)

		logger.info("Extracting flows from %d packets.", len(packets))
		self._aggregate_packets(packets)
		records = [self._flow_to_dict(flow) for flow in self._flows.values()]
		df = pd.DataFrame(records, columns=self.FEATURE_COLUMNS)
		logger.info("Extracted %d flow records.", len(df))
		return df

	def _aggregate_packets(self, packets: list[Packet]) -> None:
		"""Group packets into bidirectional flows keyed by 5-tuple."""
		window_start: float | None = None
		window_end: float | None = None

		for pkt in packets:
			if not pkt.haslayer(IP):
				continue

			ip_layer: IP = pkt[IP]
			ts: float = float(pkt.time)

			if window_start is None:
				window_start = ts
				window_end = ts + self.time_window_seconds

			if ts > window_end:
				self._flows.clear()
				window_start = ts
				window_end = ts + self.time_window_seconds

			proto = ip_layer.proto
			sport: int = 0
			dport: int = 0
			is_forward = True

			if pkt.haslayer(TCP):
				tcp_layer: TCP = pkt[TCP]
				sport = int(tcp_layer.sport)
				dport = int(tcp_layer.dport)
				is_forward = sport < dport
			elif pkt.haslayer(UDP):
				udp_layer: UDP = pkt[UDP]
				sport = int(udp_layer.sport)
				dport = int(udp_layer.dport)
				is_forward = sport < dport
			else:
				continue

			fwd = (str(ip_layer.src), str(ip_layer.dst), sport, dport, proto)
			rev = (str(ip_layer.dst), str(ip_layer.src), dport, sport, proto)
			key = fwd if is_forward else rev

			if key not in self._flows:
				self._flows[key] = FlowRecord(
					src_ip=key[0], dst_ip=key[1],
					src_port=key[2], dst_port=key[3], protocol=key[4],
					start_time=ts, end_time=ts,
				)

			flow = self._flows[key]
			self._update_flow(flow, pkt, ip_layer, ts, is_forward)

	def _update_flow(
		self,
		flow: FlowRecord,
		pkt: Packet,
		ip_layer: IP,
		ts: float,
		is_forward: bool,
	) -> None:
		"""Update a flow record with a single packet's data."""
		pkt_len = len(pkt)
		payload_len = len(bytes(ip_layer.payload)) if ip_layer.payload else 0

		if is_forward:
			flow.total_fwd_packets += 1
			flow.total_fwd_bytes += pkt_len
			if flow.last_fwd_ts is not None:
				iat = ts - flow.last_fwd_ts
				if iat > 0:
					flow.fwd_iats.append(iat)
				flow.last_fwd_ts = ts
		else:
			flow.total_bwd_packets += 1
			flow.total_bwd_bytes += pkt_len
			if flow.last_bwd_ts is not None:
				iat = ts - flow.last_bwd_ts
				if iat > 0:
					flow.bwd_iats.append(iat)
				flow.last_bwd_ts = ts

		flow.end_time = ts
		flow.ttl_values.append(int(ip_layer.ttl))

		if pkt.haslayer(TCP):
			tcp: TCP = pkt[TCP]
			flow.tcp_window_values.append(int(tcp.window))
			flow.payload_sizes.append(payload_len)

			flags = int(tcp.flags)
			if flags & 0x02:
				flow.flag_syn_count += 1
			if flags & 0x10:
				flow.flag_ack_count += 1
			if flags & 0x01:
				flow.flag_fin_count += 1
			if flags & 0x04:
				flow.flag_rst_count += 1
			if flags & 0x08:
				flow.flag_psh_count += 1
			if flags & 0x20:
				flow.flag_urg_count += 1

	def _flow_to_dict(self, flow: FlowRecord) -> dict[str, Any]:
		"""Convert a FlowRecord to a plain feature dictionary."""
		duration = max(flow.end_time - flow.start_time, 1e-6)
		total_packets = flow.total_fwd_packets + flow.total_bwd_packets
		total_bytes = flow.total_fwd_bytes + flow.total_bwd_bytes

		fwd_bytes_avg = (
			flow.total_fwd_bytes / flow.total_fwd_packets
			if flow.total_fwd_packets > 0 else 0.0
		)
		bwd_bytes_avg = (
			flow.total_bwd_bytes / flow.total_bwd_packets
			if flow.total_bwd_packets > 0 else 0.0
		)

		active_mean = float(np.mean(flow.fwd_iats)) if flow.fwd_iats else 0.0
		idle_mean = float(np.mean(flow.bwd_iats)) if flow.bwd_iats else 0.0
		port_scan_score = self._compute_port_scan_score(flow)
		entropy = self._compute_entropy(flow.payload_sizes) if flow.payload_sizes else 0.0

		return {
			"src_ip": flow.src_ip,
			"dst_ip": flow.dst_ip,
			"src_port": flow.src_port,
			"dst_port": flow.dst_port,
			"protocol": flow.protocol,
			"flow_duration": duration,
			"total_fwd_packets": flow.total_fwd_packets,
			"total_bwd_packets": flow.total_bwd_packets,
			"total_fwd_bytes": flow.total_fwd_bytes,
			"total_bwd_bytes": flow.total_bwd_bytes,
			"flow_bytes_per_sec": total_bytes / duration,
			"flow_packets_per_sec": total_packets / duration,
			"fwd_iat_mean": float(np.mean(flow.fwd_iats)) if flow.fwd_iats else 0.0,
			"fwd_iat_std": float(np.std(flow.fwd_iats)) if flow.fwd_iats else 0.0,
			"fwd_iat_max": float(np.max(flow.fwd_iats)) if flow.fwd_iats else 0.0,
			"fwd_iat_min": float(np.min(flow.fwd_iats)) if flow.fwd_iats else 0.0,
			"bwd_iat_mean": float(np.mean(flow.bwd_iats)) if flow.bwd_iats else 0.0,
			"bwd_iat_std": float(np.std(flow.bwd_iats)) if flow.bwd_iats else 0.0,
			"flag_syn_count": flow.flag_syn_count,
			"flag_ack_count": flow.flag_ack_count,
			"flag_fin_count": flow.flag_fin_count,
			"flag_rst_count": flow.flag_rst_count,
			"flag_psh_count": flow.flag_psh_count,
			"flag_urg_count": flow.flag_urg_count,
			"fwd_avg_bytes_per_pkt": fwd_bytes_avg,
			"bwd_avg_bytes_per_pkt": bwd_bytes_avg,
			"active_mean": active_mean,
			"idle_mean": idle_mean,
			"port_scan_score": port_scan_score,
			"mean_ttl": float(np.mean(flow.ttl_values)) if flow.ttl_values else 64.0,
			"mean_tcp_window": float(np.mean(flow.tcp_window_values))
			if flow.tcp_window_values else 0.0,
			"payload_entropy": entropy,
		}

	@staticmethod
	def _compute_port_scan_score(flow: FlowRecord) -> float:
		"""Return a normalised port-scan suspicion score in [0, 1]."""
		if flow.total_fwd_packets == 0:
			return 0.0
		ratio = flow.total_fwd_packets / max(1, 1)
		return min(ratio / 20.0, 1.0)

	@staticmethod
	def _compute_entropy(sizes: list[int]) -> float:
		"""Compute Shannon entropy over a list of payload sizes."""
		if not sizes:
			return 0.0
		values, counts = np.unique(sizes, return_counts=True)
		probs = counts / counts.sum()
		return float(-np.sum(probs * np.log2(probs + 1e-12)))
