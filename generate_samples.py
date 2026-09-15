#!/usr/bin/env python3
"""Generate synthetic sample datasets matching real dataset schemas."""
import csv
import random
import os

random.seed(42)

HEADERS = [
 "src_ip", "dst_ip", "src_port", "dst_port", "protocol", "flow_duration",
 "total_fwd_packets", "total_bwd_packets", "total_fwd_bytes", "total_bwd_bytes",
 "flow_bytes_per_sec", "flow_packets_per_sec",
 "fwd_iat_mean", "fwd_iat_std", "fwd_iat_max", "fwd_iat_min",
 "bwd_iat_mean", "bwd_iat_std",
 "flag_syn_count", "flag_ack_count", "flag_fin_count", "flag_rst_count",
 "flag_psh_count", "flag_urg_count",
 "fwd_avg_bytes_per_pkt", "bwd_avg_bytes_per_pkt",
 "active_mean", "idle_mean", "port_scan_score", "mean_ttl", "mean_tcp_window",
 "payload_entropy", "label", "dataset_source"
]


def derive_fields(b):
 dur = max(b["flow_duration"], 0.0001)
 return {
 "flow_bytes_per_sec": round((b["total_fwd_bytes"] + b["total_bwd_bytes"]) / dur, 2),
 "flow_packets_per_sec": round((b["total_fwd_packets"] + b["total_bwd_packets"]) / dur, 2),
 }


def build_row(base, source, label):
 r = {**base, **derive_fields(base), "dataset_source": source, "label": label}
 return [r.get(h, "") for h in HEADERS]


def generate_dataset(filename, source, labels, counts, fn):
 rows = []
 for label, cnt in zip(labels, counts):
 for _ in range(cnt):
 rows.append(build_row(fn(label), source, label))
 random.shuffle(rows)
 os.makedirs("backend/test_data", exist_ok=True)
 with open(f"backend/test_data/{filename}", "w", newline="") as f:
 writer = csv.writer(f)
 writer.writerow(HEADERS)
 writer.writerows(rows)
 lc = {}
 for r in rows:
 lc[r[-2]] = lc.get(r[-2], 0) + 1
 print(f" {filename}: {len(rows)} rows | Labels: {lc}")


# ── CICIoT2023 ─────────────────────────────────────────────────────────────
def make_ciciot(label):
 srcs = [f"192.168.1.{i}" for i in range(10, 30)]
 dsts = ["192.168.1.1", "192.168.1.2", f"10.0.0.{random.randint(1,50)}", f"203.0.113.{random.randint(1,10)}"]
 if label == "DDoS":
 return dict(src_ip=random.choice(srcs), dst_ip=random.choice(dsts),
 src_port=random.randint(1024,65535), dst_port=random.choice([80,443,8080]),
 protocol=6, flow_duration=round(random.uniform(0.01,0.5),4),
 total_fwd_packets=random.randint(500,5000), total_bwd_packets=random.randint(1,50),
 total_fwd_bytes=random.randint(500000,5000000), total_bwd_bytes=random.randint(64,5000),
 flag_syn_count=random.randint(200,3000), flag_ack_count=random.randint(0,100),
 flag_fin_count=0, flag_rst_count=0, flag_psh_count=random.randint(100,2000), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.001,0.01),6), fwd_iat_std=round(random.uniform(0.0001,0.005),6),
 fwd_iat_max=round(random.uniform(0.01,0.1),6), fwd_iat_min=round(random.uniform(0.0001,0.001),6),
 bwd_iat_mean=round(random.uniform(0.1,1.0),4), bwd_iat_std=round(random.uniform(0.01,0.5),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(40,120),2), bwd_avg_bytes_per_pkt=round(random.uniform(64,128),2),
 active_mean=round(random.uniform(0.01,0.5),4), idle_mean=0.0,
 port_scan_score=0.01, mean_ttl=round(random.uniform(30,64),1),
 mean_tcp_window=65535, payload_entropy=round(random.uniform(0.5,2.0),2))
 elif label == "Mirai":
 return dict(src_ip=random.choice(srcs), dst_ip=f"203.0.113.{random.randint(1,5)}",
 src_port=random.randint(1024,65535), dst_port=random.choice([23,2323,80,443]),
 protocol=6, flow_duration=round(random.uniform(0.5,5.0),4),
 total_fwd_packets=random.randint(50,500), total_bwd_packets=random.randint(10,100),
 total_fwd_bytes=random.randint(50000,500000), total_bwd_bytes=random.randint(1000,10000),
 flag_syn_count=random.randint(10,100), flag_ack_count=random.randint(30,200),
 flag_fin_count=random.randint(5,50), flag_rst_count=random.randint(0,10),
 flag_psh_count=random.randint(5,50), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.01,0.1),6), fwd_iat_std=round(random.uniform(0.001,0.05),6),
 fwd_iat_max=round(random.uniform(0.1,1.0),6), fwd_iat_min=round(random.uniform(0.001,0.01),6),
 bwd_iat_mean=round(random.uniform(0.1,2.0),4), bwd_iat_std=round(random.uniform(0.01,1.0),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(40,100),2), bwd_avg_bytes_per_pkt=round(random.uniform(40,100),2),
 active_mean=round(random.uniform(0.5,5.0),4), idle_mean=round(random.uniform(10,120),2),
 port_scan_score=0.05, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(2.0,5.0),2))
 elif label == "BruteForce_SSH":
 return dict(src_ip=f"203.0.113.{random.randint(1,20)}", dst_ip=random.choice(srcs),
 src_port=random.randint(1024,65535), dst_port=22,
 protocol=6, flow_duration=round(random.uniform(0.1,3.0),4),
 total_fwd_packets=random.randint(20,200), total_bwd_packets=random.randint(5,100),
 total_fwd_bytes=random.randint(2000,50000), total_bwd_bytes=random.randint(10000,100000),
 flag_syn_count=random.randint(10,100), flag_ack_count=random.randint(10,100),
 flag_fin_count=random.randint(5,50), flag_rst_count=random.randint(5,50),
 flag_psh_count=random.randint(5,50), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.05,1.0),6), fwd_iat_std=round(random.uniform(0.01,0.5),6),
 fwd_iat_max=round(random.uniform(0.5,5.0),6), fwd_iat_min=round(random.uniform(0.001,0.1),6),
 bwd_iat_mean=round(random.uniform(0.01,1.0),4), bwd_iat_std=round(random.uniform(0.001,0.5),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(50,200),2), bwd_avg_bytes_per_pkt=round(random.uniform(200,1000),2),
 active_mean=round(random.uniform(0.5,3.0),4), idle_mean=round(random.uniform(5,30),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,64),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(3.0,7.0),2))
 elif label == "Recon":
 return dict(src_ip="192.168.1.100", dst_ip="192.168.1.5",
 src_port=random.randint(1024,65535), dst_port=random.randint(1,1024),
 protocol=random.choice([6,17]), flow_duration=round(random.uniform(0.01,0.5),4),
 total_fwd_packets=random.randint(1,10), total_bwd_packets=random.randint(0,3),
 total_fwd_bytes=random.randint(64,600), total_bwd_bytes=random.randint(0,200),
 flag_syn_count=random.randint(0,10), flag_ack_count=random.randint(0,5),
 flag_fin_count=0, flag_rst_count=random.randint(0,5), flag_psh_count=0, flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.001,0.05),6), fwd_iat_std=round(random.uniform(0.0001,0.01),6),
 fwd_iat_max=round(random.uniform(0.01,0.5),6), fwd_iat_min=round(random.uniform(0.0001,0.001),6),
 bwd_iat_mean=0.0, bwd_iat_std=0.0,
 fwd_avg_bytes_per_pkt=round(random.uniform(40,80),2), bwd_avg_bytes_per_pkt=0.0,
 active_mean=round(random.uniform(0.01,0.5),4), idle_mean=round(random.uniform(10,60),2),
 port_scan_score=round(random.uniform(0.3,0.95),4), mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(0.1,2.0),2))
 else:
 return dict(src_ip=random.choice(srcs), dst_ip=random.choice(dsts),
 src_port=random.randint(1024,65535), dst_port=random.choice([22,23,53,80,443,1883,5683,123]),
 protocol=random.choice([6,17]), flow_duration=round(random.uniform(0.1,10.0),4),
 total_fwd_packets=random.randint(5,100), total_bwd_packets=random.randint(5,100),
 total_fwd_bytes=random.randint(500,50000), total_bwd_bytes=random.randint(500,50000),
 flag_syn_count=random.randint(0,5), flag_ack_count=random.randint(5,50),
 flag_fin_count=random.randint(0,5), flag_rst_count=0, flag_psh_count=random.randint(0,10), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.01,1.0),6), fwd_iat_std=round(random.uniform(0.001,0.5),6),
 fwd_iat_max=round(random.uniform(0.1,5.0),6), fwd_iat_min=round(random.uniform(0.0001,0.01),6),
 bwd_iat_mean=round(random.uniform(0.01,1.0),4), bwd_iat_std=round(random.uniform(0.001,0.5),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(50,200),2), bwd_avg_bytes_per_pkt=round(random.uniform(50,200),2),
 active_mean=round(random.uniform(1.0,10.0),4), idle_mean=round(random.uniform(10,60),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(1.0,4.0),2))


# ── LANL Authentication ────────────────────────────────────────────────────
def make_lanl(label):
 src_ip = f"10.0.{random.randint(1,5)}"
 dst_ip = f"WIN-LAB-{random.randint(1,20):02d}"
 if label == "InsiderThreat":
 return dict(src_ip=src_ip, dst_ip=dst_ip,
 src_port=random.randint(1024,65535), dst_port=random.choice([22,3389,445,139,5900]),
 protocol=6, flow_duration=round(random.uniform(5.0,3600.0),4),
 total_fwd_packets=random.randint(100,5000), total_bwd_packets=random.randint(50,2000),
 total_fwd_bytes=random.randint(50000,5000000), total_bwd_bytes=random.randint(10000,2000000),
 flag_syn_count=1, flag_ack_count=random.randint(100,5000), flag_fin_count=random.randint(1,100),
 flag_rst_count=random.randint(0,10), flag_psh_count=random.randint(10,500), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.1,5.0),6), fwd_iat_std=round(random.uniform(0.01,2.0),6),
 fwd_iat_max=round(random.uniform(1.0,30.0),6), fwd_iat_min=round(random.uniform(0.001,0.1),6),
 bwd_iat_mean=round(random.uniform(0.1,5.0),4), bwd_iat_std=round(random.uniform(0.01,2.0),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(100,500),2), bwd_avg_bytes_per_pkt=round(random.uniform(100,500),2),
 active_mean=round(random.uniform(10,600.0),4), idle_mean=round(random.uniform(5,300),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(3.0,7.0),2))
 elif label == "BruteForce_Authentication":
 return dict(src_ip=f"10.0.{random.randint(10,20)}", dst_ip=dst_ip,
 src_port=random.randint(1024,65535), dst_port=random.choice([22,3389,445,5900]),
 protocol=6, flow_duration=round(random.uniform(0.1,5.0),4),
 total_fwd_packets=random.randint(10,200), total_bwd_packets=random.randint(1,50),
 total_fwd_bytes=random.randint(1000,50000), total_bwd_bytes=random.randint(100,10000),
 flag_syn_count=random.randint(5,100), flag_ack_count=random.randint(0,50),
 flag_fin_count=random.randint(0,20), flag_rst_count=random.randint(5,50),
 flag_psh_count=random.randint(0,30), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.01,0.5),6), fwd_iat_std=round(random.uniform(0.001,0.2),6),
 fwd_iat_max=round(random.uniform(0.1,2.0),6), fwd_iat_min=round(random.uniform(0.0001,0.01),6),
 bwd_iat_mean=round(random.uniform(0.05,2.0),4), bwd_iat_std=round(random.uniform(0.001,1.0),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(40,200),2), bwd_avg_bytes_per_pkt=round(random.uniform(40,200),2),
 active_mean=round(random.uniform(0.5,10.0),4), idle_mean=round(random.uniform(1,30),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(4.0,8.0),2))
 else:
 return dict(src_ip=src_ip, dst_ip=dst_ip,
 src_port=random.randint(1024,65535), dst_port=random.choice([22,3389,445]),
 protocol=6, flow_duration=round(random.uniform(1.0,60.0),4),
 total_fwd_packets=random.randint(10,200), total_bwd_packets=random.randint(10,200),
 total_fwd_bytes=random.randint(1000,50000), total_bwd_bytes=random.randint(1000,50000),
 flag_syn_count=1, flag_ack_count=random.randint(10,200), flag_fin_count=random.randint(1,10),
 flag_rst_count=0, flag_psh_count=random.randint(1,20), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.01,1.0),6), fwd_iat_std=round(random.uniform(0.001,0.5),6),
 fwd_iat_max=round(random.uniform(0.1,5.0),6), fwd_iat_min=round(random.uniform(0.0001,0.01),6),
 bwd_iat_mean=round(random.uniform(0.01,1.0),4), bwd_iat_std=round(random.uniform(0.001,0.5),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(50,200),2), bwd_avg_bytes_per_pkt=round(random.uniform(50,200),2),
 active_mean=round(random.uniform(1.0,30.0),4), idle_mean=round(random.uniform(60,3600),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(1.0,4.0),2))


# ── DARPA ──────────────────────────────────────────────────────────────────
def make_darpa(label):
 if label == "Spoofing":
 return dict(src_ip=f"172.16.112.{random.randint(1,10)}", dst_ip=f"172.16.113.{random.randint(1,10)}",
 src_port=random.randint(1024,65535), dst_port=random.choice([23,79,513]),
 protocol=6, flow_duration=round(random.uniform(0.1,10.0),4),
 total_fwd_packets=random.randint(5,200), total_bwd_packets=random.randint(0,50),
 total_fwd_bytes=random.randint(500,50000), total_bwd_bytes=random.randint(0,5000),
 flag_syn_count=random.randint(0,50), flag_ack_count=random.randint(0,20),
 flag_fin_count=random.randint(0,10), flag_rst_count=random.randint(0,20),
 flag_psh_count=random.randint(0,30), flag_urg_count=random.randint(0,5),
 fwd_iat_mean=round(random.uniform(0.01,1.0),6), fwd_iat_std=round(random.uniform(0.001,0.5),6),
 fwd_iat_max=round(random.uniform(0.1,5.0),6), fwd_iat_min=round(random.uniform(0.0001,0.01),6),
 bwd_iat_mean=0.0, bwd_iat_std=0.0,
 fwd_avg_bytes_per_pkt=round(random.uniform(40,150),2), bwd_avg_bytes_per_pkt=0.0,
 active_mean=round(random.uniform(0.1,5.0),4), idle_mean=round(random.uniform(5,120),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(2.0,6.0),2))
 elif label == "BufferOverflow":
 return dict(src_ip=f"172.16.114.{random.randint(1,10)}", dst_ip="172.16.115.50",
 src_port=random.randint(1024,65535), dst_port=random.choice([21,23,25,110,143]),
 protocol=6, flow_duration=round(random.uniform(0.5,30.0),4),
 total_fwd_packets=random.randint(10,500), total_bwd_packets=random.randint(0,20),
 total_fwd_bytes=random.randint(1000,500000), total_bwd_bytes=random.randint(0,2000),
 flag_syn_count=1, flag_ack_count=random.randint(0,10), flag_fin_count=random.randint(0,10),
 flag_rst_count=random.randint(0,20), flag_psh_count=random.randint(10,200), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.01,1.0),6), fwd_iat_std=round(random.uniform(0.001,0.5),6),
 fwd_iat_max=round(random.uniform(0.1,5.0),6), fwd_iat_min=round(random.uniform(0.0001,0.01),6),
 bwd_iat_mean=round(random.uniform(0.5,30.0),4), bwd_iat_std=round(random.uniform(0.1,10.0),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(50,300),2), bwd_avg_bytes_per_pkt=round(random.uniform(200,1000),2),
 active_mean=round(random.uniform(0.5,15.0),4), idle_mean=round(random.uniform(5,60),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(5.0,8.0),2))
 elif label == "PortScan":
 return dict(src_ip=f"172.16.116.{random.randint(1,10)}", dst_ip=f"172.16.117.{random.randint(1,20)}",
 src_port=random.randint(1024,65535), dst_port=random.randint(1,1024),
 protocol=random.choice([6,17]), flow_duration=round(random.uniform(0.001,0.1),6),
 total_fwd_packets=random.randint(1,5), total_bwd_packets=random.randint(0,2),
 total_fwd_bytes=random.randint(60,300), total_bwd_bytes=random.randint(0,100),
 flag_syn_count=random.randint(0,5), flag_ack_count=0, flag_fin_count=0,
 flag_rst_count=random.randint(0,3), flag_psh_count=0, flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.0001,0.01),8), fwd_iat_std=round(random.uniform(0.00001,0.001),8),
 fwd_iat_max=round(random.uniform(0.001,0.1),6), fwd_iat_min=round(random.uniform(0.00001,0.001),8),
 bwd_iat_mean=0.0, bwd_iat_std=0.0,
 fwd_avg_bytes_per_pkt=round(random.uniform(40,80),2), bwd_avg_bytes_per_pkt=0.0,
 active_mean=round(random.uniform(0.001,0.1),6), idle_mean=round(random.uniform(1,30),2),
 port_scan_score=round(random.uniform(0.5,0.98),4), mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(0.1,1.5),2))
 elif label == "Neptune":
 return dict(src_ip=f"172.16.118.{random.randint(1,10)}", dst_ip=f"172.16.119.{random.randint(1,20)}",
 src_port=random.randint(1024,65535), dst_port=random.choice([21,22,23,25,80]),
 protocol=6, flow_duration=round(random.uniform(0.01,5.0),4),
 total_fwd_packets=random.randint(5,500), total_bwd_packets=random.randint(0,10),
 total_fwd_bytes=random.randint(500,200000), total_bwd_bytes=random.randint(0,1000),
 flag_syn_count=random.randint(5,400), flag_ack_count=random.randint(0,5),
 flag_fin_count=0, flag_rst_count=random.randint(0,100), flag_psh_count=random.randint(0,50), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.001,0.1),6), fwd_iat_std=round(random.uniform(0.0001,0.05),6),
 fwd_iat_max=round(random.uniform(0.01,1.0),6), fwd_iat_min=round(random.uniform(0.0001,0.001),6),
 bwd_iat_mean=0.0, bwd_iat_std=0.0,
 fwd_avg_bytes_per_pkt=round(random.uniform(40,80),2), bwd_avg_bytes_per_pkt=0.0,
 active_mean=round(random.uniform(0.1,5.0),4), idle_mean=round(random.uniform(5,60),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,64),1),
 mean_tcp_window=65535, payload_entropy=round(random.uniform(0.1,2.0),2))
 else:
 return dict(src_ip=f"172.16.{random.randint(0,255)}.{random.randint(1,254)}",
 dst_ip=f"172.16.{random.randint(0,255)}.{random.randint(1,254)}",
 src_port=random.randint(1024,65535), dst_port=random.choice([21,22,23,25,53,80,110,143,443,993]),
 protocol=random.choice([6,17]), flow_duration=round(random.uniform(0.1,30.0),4),
 total_fwd_packets=random.randint(5,200), total_bwd_packets=random.randint(5,200),
 total_fwd_bytes=random.randint(500,100000), total_bwd_bytes=random.randint(500,100000),
 flag_syn_count=1, flag_ack_count=random.randint(10,200), flag_fin_count=random.randint(1,10),
 flag_rst_count=0, flag_psh_count=random.randint(1,20), flag_urg_count=0,
 fwd_iat_mean=round(random.uniform(0.01,1.0),6), fwd_iat_std=round(random.uniform(0.001,0.5),6),
 fwd_iat_max=round(random.uniform(0.1,5.0),6), fwd_iat_min=round(random.uniform(0.0001,0.01),6),
 bwd_iat_mean=round(random.uniform(0.01,1.0),4), bwd_iat_std=round(random.uniform(0.001,0.5),4),
 fwd_avg_bytes_per_pkt=round(random.uniform(50,300),2), bwd_avg_bytes_per_pkt=round(random.uniform(50,300),2),
 active_mean=round(random.uniform(1.0,30.0),4), idle_mean=round(random.uniform(10,300),2),
 port_scan_score=0.0, mean_ttl=round(random.uniform(30,128),1),
 mean_tcp_window=random.randint(1024,65535), payload_entropy=round(random.uniform(1.0,4.0),2))


if __name__ == "__main__":
 print("Generating synthetic dataset samples...\n")
 generate_dataset("ciciot2023_sample.csv", "CICIoT2023",
 ["DDoS", "Mirai", "BruteForce_SSH", "Recon", "BENIGN"], [50, 50, 40, 40, 60], make_ciciot)
 generate_dataset("lanl_sample.csv", "LANL_Authentication",
 ["InsiderThreat", "BruteForce_Authentication", "BENIGN"], [50, 50, 70], make_lanl)
 generate_dataset("darpa_sample.csv", "DARPA_IDS",
 ["Spoofing", "BufferOverflow", "PortScan", "Neptune", "BENIGN"], [40, 40, 40, 50, 60], make_darpa)
 print("\nDone! Files saved to backend/test_data/")
