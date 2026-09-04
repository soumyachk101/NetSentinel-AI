"""MITRE ATT&CK stage mapper for NetSentinel AI.

Implements the :class:`MITREStageMapper` which maps network traffic
features to MITRE ATT&CK attack stages following the exact
mapping defined in ``docs/06-schema.md`` section 7.

Stages:
- normal (0)
- reconnaissance (1)
- initial_access (2)
- lateral_movement (3)
- command_and_control (4)
- exfiltration (5)
"""

from __future__ import annotations

import logging
from typing import Any, Optional

import numpy as np

logger = logging.getLogger(__name__)


ATTACK_STAGE_MAPPING: dict[str, dict[str, Any]] = {
	"normal": {
		"stage": 0,
		"mitre_tactics": [],
		"techniques": [],
		"indicators": ["low_port_scan_score", "normal_flow_patterns"],
	},
	"reconnaissance": {
		"stage": 1,
		"mitre_tactics": ["TA0043 - Reconnaissance"],
		"techniques": ["T1595", "T1592", "T1590"],
		"indicators": ["high_port_scan_score", "sequential_port_access", "high_unique_dst_ips"],
	},
	"initial_access": {
		"stage": 2,
		"mitre_tactics": ["TA0001 - Initial Access"],
		"techniques": ["T1190", "T1566", "T1133"],
		"indicators": ["exploit_payload_patterns", "unusual_port_combinations"],
	},
	"lateral_movement": {
		"stage": 3,
		"mitre_tactics": ["TA0008 - Lateral Movement"],
		"techniques": ["T1021", "T1087", "T1047"],
		"indicators": ["new_internal_connections", "passwd_hash_transfer_patterns"],
	},
	"command_and_control": {
		"stage": 4,
		"mitre_tactics": ["TA0011 - Command and Control"],
		"techniques": ["T1071", "T1105", "T1095"],
		"indicators": ["beacon_patterns", "unusual_dns_queries"],
	},
	"exfiltration": {
		"stage": 5,
		"mitre_tactics": ["TA0010 - Exfiltration"],
		"techniques": ["T1041", "T1567", "T1048"],
		"indicators": ["high_outbound_bytes", "large_file_transfer_patterns"],
	},
}

STAGE_ORDER = [
	"normal",
	"reconnaissance",
	"initial_access",
	"lateral_movement",
	"command_and_control",
	"exfiltration",
]


class MITREStageMapper:
	"""Map network traffic features to MITRE ATT&CK attack stages.

	Uses lightweight rule-based detection to identify attack indicators
	from flow and packet features, then maps the most severe detected
	indicator to the corresponding MITRE stage.

	Parameters
	----------
	confidence_threshold : float
		Minimum confidence required to assign a non-normal stage.
		Defaults to 0.3.
	"""

	def __init__(self, confidence_threshold: float = 0.3) -> None:
		self.confidence_threshold = confidence_threshold
		self._technique_rules: list[dict[str, Any]] = []
		self._register_default_rules()

	def map_stage(self, features: dict[str, float]) -> dict[str, Any]:
		"""Map a feature dictionary to the most likely MITRE ATT&CK stage.

		Parameters
		----------
		features : dict
			Dictionary of feature name to float value.

		Returns
		-------
		dict
			Mapping result with keys: ``stage``, ``mitre_tactics``,
			``techniques``, ``confidence``, ``detected_indicators``.
		"""
		detected: dict[str, float] = {}
		for rule in self._technique_rules:
			triggered, conf = rule["fn"](features)
			if triggered:
				detected[rule["stage"]] = detected.get(rule["stage"], 0.0) + conf

		if not detected:
			return self._format_result(
				stage="normal",
				confidence=1.0,
				detected_indicators=["no_suspicious_patterns"],
			)

		best_stage = max(detected, key=detected.get)
		best_conf = detected[best_stage]

		matched_rules = sum(
			1 for r in self._technique_rules if r["stage"] == best_stage and r["fn"](features)[0]
		)
		if matched_rules > 0:
			best_conf = min(best_conf / matched_rules, 1.0)

		if best_stage == "normal" or best_conf < self.confidence_threshold:
			return self._format_result(
				stage="normal",
				confidence=1.0 - best_conf,
				detected_indicators=list(detected.keys()),
			)

		mapping = ATTACK_STAGE_MAPPING.get(best_stage, ATTACK_STAGE_MAPPING["normal"])
		return {
			"stage": best_stage,
			"stage_id": mapping["stage"],
			"mitre_tactics": mapping["mitre_tactics"],
			"techniques": mapping["techniques"],
			"confidence": round(best_conf, 4),
			"detected_indicators": mapping["indicators"],
		}

	def _register_default_rules(self) -> None:
		"""Register the default rule-based detection heuristics."""
		rules = [
			self._rule_port_scan,
			self._rule_syn_flood,
			self._rule_ack_flood,
			self._rule_unusual_rdp_smb,
			self._rule_new_internal_connections,
			self._rule_beaconing,
			self._rule_high_outbound_bytes,
			self._rule_exploit_payload,
			self._rule_dns_tunneling,
		]
		for fn in rules:
			self._technique_rules.append(
				{
					"name": fn.__name__,
					"stage": "reconnaissance" if "scan" in fn.__name__ else (
						"command_and_control" if "flood" in fn.__name__ or "beacon" in fn.__name__ or "dns" in fn.__name__
						else "initial_access" if "exploit" in fn.__name__
						else "lateral_movement" if "internal" in fn.__name__ or "rdp" in fn.__name__ or "smb" in fn.__name__
						else "exfiltration" if "outbound" in fn.__name__
						else "reconnaissance"
					),
					"fn": fn,
				}
			)

	@staticmethod
	def _rule_port_scan(f: dict[str, float]) -> tuple[bool, float]:
		"""Port scan detection heuristic."""
		score = f.get("port_scan_score", 0.0)
		unique_dst = f.get("unique_dst_ips", 0.0)
		triggered = score > 0.4 or unique_dst > 50
		confidence = max(score, unique_dst / 100.0)
		return triggered, min(confidence, 1.0)

	@staticmethod
	def _rule_syn_flood(f: dict[str, float]) -> tuple[bool, float]:
		"""SYN flood detection heuristic."""
		score = f.get("syn_flood_score", 0.0)
		rst_ratio = f.get("rst_ratio", 0.0)
		triggered = score > 0.5 or rst_ratio > 0.6
		confidence = max(score, rst_ratio)
		return triggered, min(confidence, 1.0)

	@staticmethod
	def _rule_ack_flood(f: dict[str, float]) -> tuple[bool, float]:
		"""ACK flood detection heuristic."""
		score = f.get("ack_flood_score", 0.0)
		triggered = score > 0.5
		return triggered, min(score, 1.0)

	@staticmethod
	def _rule_unusual_rdp_smb(f: dict[str, float]) -> tuple[bool, float]:
		"""Unusual RDP/SMB connection heuristic."""
		dst_port = f.get("dst_port", 0.0)
		unusual = dst_port in (3389, 445, 139)
		return unusual, 0.7 if unusual else 0.0

	@staticmethod
	def _rule_new_internal_connections(f: dict[str, float]) -> tuple[bool, float]:
		"""New internal connections heuristic."""
		new_conn = f.get("new_connections_per_sec", 0.0)
		unique_dst = f.get("unique_dst_ips", 0.0)
		triggered = new_conn > 5.0 and unique_dst > 10
		confidence = min(new_conn / 20.0, 1.0)
		return triggered, confidence

	@staticmethod
	def _rule_beaconing(f: dict[str, float]) -> tuple[bool, float]:
		"""Beacon pattern detection heuristic."""
		iat_mean = f.get("fwd_iat_mean", 0.0)
		iat_std = f.get("fwd_iat_std", 0.0)
		if iat_mean > 0 and iat_std > 0:
			cv = iat_std / iat_mean
			triggered = cv < 0.3 and iat_mean < 10.0
			confidence = max(0.0, 1.0 - cv) if triggered else 0.0
		else:
			triggered = False
			confidence = 0.0
		return triggered, min(confidence, 1.0)

	@staticmethod
	def _rule_high_outbound_bytes(f: dict[str, float]) -> tuple[bool, float]:
		"""High outbound bytes heuristic."""
		bps = f.get("bytes_per_sec", 0.0)
		total_bytes = f.get("total_bytes", 0.0)
		triggered = bps > 1_000_000 or total_bytes > 100_000_000
		confidence = min(bps / 2_000_000.0, 1.0)
		return triggered, confidence

	@staticmethod
	def _rule_exploit_payload(f: dict[str, float]) -> tuple[bool, float]:
		"""Exploit payload pattern heuristic."""
		entropy = f.get("payload_entropy", 0.0)
		avg_payload = f.get("avg_payload_size", 0.0)
		triggered = entropy > 7.0 and avg_payload > 500
		confidence = min(entropy / 8.0, 1.0)
		return triggered, confidence

	@staticmethod
	def _rule_dns_tunneling(f: dict[str, float]) -> tuple[bool, float]:
		"""DNS tunneling heuristic."""
		entropy = f.get("dst_port_entropy", 0.0)
		port_scan = f.get("port_scan_score", 0.0)
		triggered = entropy > 3.0 and port_scan < 0.3
		confidence = min(entropy / 5.0, 1.0)
		return triggered, confidence

	def classify_with_lstm(
		self,
		state_history: "np.ndarray", # type: ignore[name-defined]
		hidden_dim: int = 64,
		num_layers: int = 1,
	) -> str:
		"""Classify attack phase using a lightweight LSTM over state history.

		Parameters
		----------
		state_history : np.ndarray
			Array of shape ``(seq_len, state_dim)`` representing past states.
		hidden_dim : int
			LSTM hidden dimension. Defaults to 64.
		num_layers : int
			Number of LSTM layers. Defaults to 1.

		Returns
		-------
		str
			Predicted stage name.
		"""
		try:
			import torch
			import torch.nn as nn

			class _PhaseLSTM(nn.Module):
				def __init__(self, state_dim: int, hidden_dim: int, num_stages: int):
					super().__init__()
					self.lstm = nn.LSTM(
						state_dim, hidden_dim, num_layers=num_layers, batch_first=True
					)
					self.fc = nn.Linear(hidden_dim, num_stages)

				def forward(self, x):
					out, _ = self.lstm(x)
					return self.fc(out[:, -1, :])

			state_dim = state_history.shape[-1]
			num_stages = len(STAGE_ORDER)
			model = _PhaseLSTM(state_dim, hidden_dim, num_stages)

			x = torch.tensor(state_history, dtype=torch.float32).unsqueeze(0)
			target = torch.tensor([state_history.argmax(axis=None) % num_stages])
			criterion = nn.CrossEntropyLoss()
			optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

			for _ in range(20):
				optimizer.zero_grad()
				logits = model(x)
				loss = criterion(logits, target)
				loss.backward()
				optimizer.step()

			with torch.no_grad():
				pred_idx = model(x).argmax(dim=1).item()
				return STAGE_ORDER[pred_idx]
		except Exception as exc:
			logger.warning("LSTM phase classification failed: %s", exc)
			return "normal"

	def _format_result(
		self,
		stage: str,
		confidence: float,
		detected_indicators: list[str],
	) -> dict[str, Any]:
		mapping = ATTACK_STAGE_MAPPING.get(stage, ATTACK_STAGE_MAPPING["normal"])
		return {
			"stage": stage,
			"stage_id": mapping["stage"],
			"mitre_tactics": mapping["mitre_tactics"],
			"techniques": mapping["techniques"],
			"confidence": round(float(confidence), 4),
			"detected_indicators": detected_indicators,
		}
