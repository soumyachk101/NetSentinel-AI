"""NetSentinel AI - Dashboard utility functions."""

import csv
import io
import random
import time
from datetime import datetime, timedelta
from typing import Any

from dashboard.config import MITRE_STAGES, MITRE_TECHNIQUES, THREAT_THRESHOLDS


def format_bytes(num_bytes: float) -> str:
	"""Format bytes into human-readable string."""
	for unit in ["B", "KB", "MB", "GB", "TB"]:
		if abs(num_bytes) < 1024.0:
			return f"{num_bytes:.1f} {unit}"
		num_bytes /= 1024.0
	return f"{num_bytes:.1f} PB"


def format_duration(seconds: float) -> str:
	"""Format seconds into human-readable duration string."""
	if seconds < 60:
		return f"{seconds:.0f}s"
	elif seconds < 3600:
		return f"{seconds / 60:.1f}m"
	elif seconds < 86400:
		return f"{seconds / 3600:.1f}h"
	else:
		return f"{seconds / 86400:.1f}d"


def get_threat_color(probability: float) -> str:
	"""Return hex color based on threat probability (0-1)."""
	if probability >= THREAT_THRESHOLDS["critical"]:
		return "#ef4444"
	elif probability >= THREAT_THRESHOLDS["threat"]:
		return "#f97316"
	elif probability >= THREAT_THRESHOLDS["warning"]:
		return "#eab308"
	else:
		return "#22c55e"


def get_threat_label(probability: float) -> str:
	"""Return threat label based on probability."""
	if probability >= THREAT_THRESHOLDS["critical"]:
		return "CRITICAL"
	elif probability >= THREAT_THRESHOLDS["threat"]:
		return "THREAT"
	elif probability >= THREAT_THRESHOLDS["warning"]:
		return "WARNING"
	else:
		return "SAFE"


def get_threat_bg_color(probability: float) -> str:
	"""Return semi-transparent background color for threat level."""
	color = get_threat_color(probability)
	r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
	return f"rgba({r},{g},{b},0.15)"


def validate_file(file: Any, max_size_mb: int = 500) -> tuple:
	"""Validate uploaded file."""
	if file is None:
		return False, "No file provided."
	allowed_ext = {".pcap", ".pcapng", ".csv"}
	file_ext = "." + file.name.split(".")[-1].lower()
	if file_ext not in allowed_ext:
		return False, f"Unsupported format '{file_ext}'. Allowed: PCAP, CSV."
	file_size_mb = file.size / (1024 * 1024)
	if file_size_mb > max_size_mb:
		return False, f"File too large ({file_size_mb:.1f} MB). Max: {max_size_mb} MB."
	return True, ""


def export_to_csv(data: list, filename: str = "netsentinel_export.csv") -> bytes:
	"""Export list of dicts to CSV bytes."""
	if not data:
		return b""
	output = io.StringIO()
	writer = csv.DictWriter(output, fieldnames=data[0].keys())
	writer.writeheader()
	writer.writerows(data)
	return output.getvalue().encode("utf-8")


def generate_mock_predictions(n_windows: int = 20) -> dict:
	"""Generate realistic mock prediction data for demo mode."""
	now = datetime.now()
	predictions = []
	base_prob = 0.35
	
	for i in range(n_windows):
		timestamp = now - timedelta(minutes=(n_windows - i) * 2)
		phase = i / n_windows
		if phase < 0.3:
			prob = base_prob + random.uniform(-0.1, 0.1) + (phase / 0.3) * 0.15
		elif phase < 0.5:
			prob = base_prob + 0.15 + random.uniform(-0.05, 0.1) + ((phase - 0.3) / 0.2) * 0.2
		elif phase < 0.7:
			prob = base_prob + 0.35 + random.uniform(-0.05, 0.08) + ((phase - 0.5) / 0.2) * 0.2
		elif phase < 0.85:
			prob = base_prob + 0.55 + random.uniform(-0.05, 0.05) + ((phase - 0.7) / 0.15) * 0.15
		else:
			prob = base_prob + 0.70 + random.uniform(-0.03, 0.08)
		
		prob = max(0.0, min(1.0, prob))
		stage_idx = 0
		if prob >= 0.85:
			stage_idx = 5
		elif prob >= 0.70:
			stage_idx = 4
		elif prob >= 0.50:
			stage_idx = 3
		elif prob >= 0.30:
			stage_idx = 2
		elif prob > 0.15:
			stage_idx = 1
		
		predictions.append({"timestamp": timestamp.isoformat(), "window_id": i + 1, "infiltration_probability": round(prob, 4), "predicted_stage": MITRE_STAGES[stage_idx], "stage_index": stage_idx, "confidence": round(0.75 + random.uniform(0, 0.20), 4)})
	
	return {"timeline": predictions, "current_probability": predictions[-1]["infiltration_probability"] if predictions else 0.0, "current_stage": predictions[-1]["predicted_stage"] if predictions else "Normal", "peak_probability": max(p["infiltration_probability"] for p in predictions) if predictions else 0.0, "avg_probability": sum(p["infiltration_probability"] for p in predictions) / len(predictions) if predictions else 0.0}


def generate_mock_topology(n_nodes: int = 15) -> tuple:
	"""Generate realistic mock network topology for demo mode."""
	node_types = ["server", "workstation", "firewall", "router", "database"]
	nodes = []
	
	for i in range(n_nodes):
		ip_octet1 = random.choice(["10", "192.168", "172.16"])
		ip_octet2 = random.randint(0, 255)
		ip_octet3 = random.randint(0, 255)
		ip_octet4 = random.randint(1, 254)
		ip = f"{ip_octet1}.{ip_octet2}.{ip_octet3}.{ip_octet4}"
		risk = random.uniform(0.0, 0.95)
		node_type = random.choice(node_types)
		
		nodes.append({"id": ip, "label": ip, "title": f"IP: {ip}\nType: {node_type}\nRisk: {risk:.0%}\nFlows: {random.randint(5, 500)}", "value": random.randint(10, 100), "color": get_threat_color(risk), "shape": "dot", "size": random.randint(15, 40), "risk_score": round(risk, 2), "node_type": node_type, "flow_count": random.randint(5, 500)})
	
	edges = []
	for _ in range(random.randint(n_nodes, n_nodes * 3)):
		src = random.choice(nodes)["id"]
		dst = random.choice(nodes)["id"]
		if src != dst:
			edges.append({"source": src, "target": dst, "value": random.randint(1, 50), "title": f"Traffic: {random.randint(1, 10000)} MB\nProtocol: {random.choice(['TCP', 'UDP', 'HTTP', 'HTTPS'])}", "color": f"rgba(148,163,184,{random.uniform(0.1, 0.4)})"})
	
	return nodes, edges


def generate_mock_shap_values() -> dict:
	"""Generate realistic mock SHAP feature importance values."""
	features = [("flow_duration", random.uniform(0.15, 0.35)), ("bytes_per_sec", random.uniform(0.10, 0.28)), ("dst_port_entropy", random.uniform(0.05, 0.20)), ("packet_size_variance", random.uniform(0.04, 0.18)), ("src_port_diversity", random.uniform(0.03, 0.15)), ("tcp_flag_ratio", random.uniform(0.02, 0.14)), ("connection_rate", random.uniform(0.02, 0.12)), ("payload_entropy", random.uniform(0.01, 0.10)), ("flow_bytes_sent", random.uniform(0.01, 0.08)), ("inter_arrival_time", random.uniform(0.005, 0.06))]
	
	result = {}
	for name, magnitude in features:
		if random.random() > 0.3:
			result[name] = round(random.uniform(0.01, magnitude), 4)
		else:
			result[name] = round(random.uniform(-magnitude, -0.01), 4)
	
	return dict(sorted(result.items(), key=lambda x: abs(x[1]), reverse=True))


def generate_mock_flows(n: int = 25) -> list:
	"""Generate mock flagged network flows."""
	flows = []
	for i in range(n):
		src = f"10.0.{random.randint(0,255)}.{random.randint(1,254)}"
		dst = f"192.168.{random.randint(0,255)}.{random.randint(1,254)}"
		prob = random.uniform(0.3, 0.98)
		stage_idx = 0
		if prob >= 0.85:
			stage_idx = 5
		elif prob >= 0.70:
			stage_idx = 4
		elif prob >= 0.50:
			stage_idx = 3
		elif prob >= 0.30:
			stage_idx = 2
		elif prob > 0.15:
			stage_idx = 1
		
		shap_features = generate_mock_shap_values()
		top_feature = max(shap_features, key=lambda k: abs(shap_features[k]))
		
		flows.append({"source_ip": src, "destination_ip": dst, "port": random.choice([22, 23, 25, 53, 80, 443, 445, 3389, 8080, 4443]), "protocol": random.choice(["TCP", "UDP", "HTTP", "HTTPS", "SSH"]), "attack_stage": MITRE_STAGES[stage_idx], "probability": round(prob, 4), "top_feature": top_feature, "flow_id": f"flow_{i+1:04d}", "timestamp": (datetime.now() - timedelta(minutes=random.randint(0, 120))).isoformat()})
	
	return sorted(flows, key=lambda x: x["probability"], reverse=True)


def generate_full_mock_results() -> dict:
	"""Generate complete mock analysis results."""
	predictions = generate_mock_predictions(20)
	nodes, edges = generate_mock_topology(15)
	shap_values = generate_mock_shap_values()
	flows = generate_mock_flows(25)
	current_prob = predictions["current_probability"]
	
	return {"session_id": f"mock_{int(time.time())}", "filename": "demo_capture.pcap", "timestamp": datetime.now().isoformat(), "threat_level": {"probability": current_prob, "label": get_threat_label(current_prob), "color": get_threat_color(current_prob)}, "metrics": {"threat_level": get_threat_label(current_prob), "active_flows": random.randint(5000, 50000), "attack_stage": predictions["current_stage"], "model_confidence": f"{random.randint(78, 96)}%", "data_processed": format_bytes(random.randint(100_000_000, 5_000_000_000))}, "predictions": predictions, "topology": {"nodes": nodes, "edges": edges}, "shap_values": shap_values, "flagged_flows": flows, "processing_time": round(random.uniform(3.2, 15.8), 1), "total_packets": random.randint(100_000, 5_000_000)}
