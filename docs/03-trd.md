# Technical Requirements Document (TRD)

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│ INPUT LAYER │
│ ┌──────────┐ ┌──────────┐ ┌──────────────────┐ │
│ │ PCAP │ │ NetFlow │ │ Live Interface │ │
│ │ Files │ │ CSV │ │ (optional) │ │
│ └────┬─────┘ └────┬─────┘ └────────┬─────────┘ │
│ └──────────────┼────────────────┘ │
│ ▼ │
│ ┌──────────────────────────────────────────┐ │
│ │ Feature Extraction Pipeline │ │
│ │ ┌─────────────┐ ┌─────────────────┐ │ │
│ │ │CICFlowMeter │ │ Scapy/PyShark │ │ │
│ │ │(flow-level) │ │(packet-level) │ │ │
│ │ └──────┬──────┘ └──────┬─────────┘ │ │
│ │ └─────────────────┘ │ │
│ │ → Normalized Feature Matrix │ │
│ └────────────────────┬────────────────────┘ │
└────────────────────────┼───────────────────────────────────┘
 ▼
┌─────────────────────────────────────────────────────────┐
│ WORLD MODEL LAYER │
│ ┌──────────────────────────────────────────────┐ │
│ │ State Representation │ │
│ │ ┌─────────────┐ ┌─────────────────┐ │ │
│ │ │Feature Vec │ │ Graph (GNN) │ │ │
│ │ │(LSTM/Trans) │ │ Nodes=Hosts │ │ │
│ │ └──────┬──────┘ │ Edges=Flows │ │ │
│ │ └─────────┴──────┬────────┘ │ │
│ │ ▼ │ │
│ │ ┌──────────────────────────────────────┐ │ │
│ │ │ Dynamics Learner: P(S_{t+1}|S_t) │ │ │
│ │ │ • LSTM / Temporal Transformer │ │ │
│ │ │ • Graph Neural Network (GNN) │ │ │
│ │ │ • Supervised on attack timelines │ │ │
│ │ └──────────────────┬──────────────────┘ │ │
│ │ ▼ │ │
│ │ ┌──────────────────────────────────────┐ │ │
│ │ │ K-Step Forward Simulator │ │ │
│ │ │ Roll out: S_t → S_{t+1} → ... → S_{t+K}│ │ │
│ │ └──────────────────────────────────────┘ │ │
│ └───────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
 ▼
┌─────────────────────────────────────────────────────────┐
│ OUTPUT LAYER │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ Infiltration │ │ MITRE ATT&CK │ │Explainability│ │
│ │ Probability │ │ Stage Map │ │(SHAP/Attn) │ │
│ │ Score │ │Recon→Init→ │ │Top contrib. │ │
│ │(time-series) │ │LatMov→C2→ │ │features │ │
│ │ │ │Exfil │ │ │ │
│ └──────┬───────┘ └──────┬──────┘ └──────┬──────┘ │
│ └─────────────────┼────────────────┘ │
│ ▼ │
│ ┌──────────────────────────────────────────┐ │
│ │ Dashboard (Streamlit/Flask) │ │
│ │ • Probability Timeline │ │
│ │ • Flagged Flows │ │
│ │ • Attack Stage Annotations │ │
│ │ • SHAP Feature Importance │ │
│ └──────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

---

## 2. Technology Stack

### Backend
| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| ML Framework | PyTorch | 2.x | World model training & inference |
| Graph Neural Networks | PyTorch Geometric (PyG) | 2.x | Graph-based state representation |
| Feature Extraction | Scapy + CICFlowMeter | latest | PCAP parsing, flow feature extraction |
| Network Analysis | Zeek | latest | Optional, for real-time monitoring |
| Explainability | SHAP + Captum | latest | Feature attribution |
| API Server | FastAPI | latest | REST API for pipeline |
| Task Queue | Celery + Redis | latest | Async PCAP processing |
| Database | PostgreSQL + TimescaleDB | latest | Time-series flow data |
| Message Broker | Redis | latest | Caching, task queue |

### Frontend
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Dashboard | Streamlit | Demo interface |
| Visualization | Plotly + D3.js | Charts, network topology |
| Network Graph | vis.js / Cytoscape.js | Network topology visualization |

### DevOps
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Containerization | Docker + Docker Compose | Reproducible deployment |
| ML Tracking | MLflow (optional) | Experiment tracking |

---

## 3. Data Pipeline

### 3.1 Feature Extraction Pipeline

**Flow-Level Features (from CICFlowMeter / Zeek):**
- src_ip, dst_ip, src_port, dst_port
- protocol
- tcp_flags (SYN, ACK, FIN, RST, PSH, URG bitmask)
- flow_duration
- total_fwd_packets, total_bwd_packets
- total_fwd_bytes, total_bwd_bytes
- flow_bytes_per_sec, flow_packets_per_sec
- iat_mean, iat_std, iat_max, iat_min (inter-arrival time)
- fwd_iat_mean, bwd_iat_mean
- bidirectional_flow_ratio

**Packet-Level Features (from Scapy/PyShark):**
- ttl_mean, ttl_std (per session)
- tcp_window_size
- ip_fragment_flags
- payload_size_distribution
- port_scan_signature (sequential/randomized access)
- retransmission_count
- syn_ack_ratio

### 3.2 State Representation

The 32-dimensional state vector at time t captures:
- Aggregated flow statistics (active flows, byte/packet rates)
- TCP flag distributions (normalized ratios)
- Behavioral scores (port scan, SYN flood, retransmission rate)
- Connection patterns (unique IPs, new connection rate)
- Packet-level aggregations (TTL, window size, payload entropy)
- Derived features (destination port entropy)

### 3.3 Graph Representation (for GNN)
- **Nodes**: Unique IP addresses with features (port count, packet count, byte count, historical risk score)
- **Edges**: Active flows between IPs with features (duration, bytes, flags, protocol, timestamp delta)

---

## 4. World Model Architecture

### 4.1 Recommended Architecture: TGAT + EvolveGCN Hybrid

**Graph Construction (Bipartite Host-Flow Graph):**
- **Node types**: Host nodes (one per unique internal IP) + Flow/edge nodes (bipartite)
- **Host node features**: byte throughput per direction, packet rate, distinct destination port count, proportion of TCP SYN/FIN/RST flags, average TTL, retransmission count, port entropy
- **Edge features**: flow duration, bytes, packets, TCP flags, protocol, timestamp delta
- **Graph snapshot G_t**: Updated per time window (30s-5min sliding window)
- **Temporal sequence**: G_1, G_2, ..., G_T — evolving graph with changing node/edge sets

**GNN Encoder — Recommended: TGAT (Temporal Graph Attention Transformer):**
- Temporal attention with time-decay mechanism (newer flows dominate)
- Handles continuous-time edge events (natural for NetFlow/IPFIX streaming)
- Node positional encoding via time delta (sinusoidal or learned embeddings)
- Multi-head attention over temporal neighbor events
- Reference: Xu et al., ICLR 2021 Workshop (arXiv 2101.06844)

**EvolveGCN Augmentation:**
- Wrap GCN weight matrix W_t in an LSTM cell: W_{t+1} = LSTM(W_t, h_t)
- Handles host churn (new IPs, stale IPs) — novel hosts get meaningful embeddings
- Reference: Pareja et al., AAAI 2020 (arXiv 1902.10191)

**World Model Dynamics — Causal Transformer Prior:**
- Sequence of latent vectors [z_{t-W+1}, ..., z_t] fed to causal Transformer
- 4-6 layers, 8 attention heads, d_model=256
- Predicts z_{t+1} given z_{<=t} (autoregressive)
- Training: MSE between predicted and actual encoder output (teacher forcing)
- Mitigate error accumulation: scheduled sampling, cap K at 8-10 steps

**Alternative: Latent ODE** (Rubanova et al., NeurIPS 2019)
- Encode G_t to z(t) at irregular timestamps
- Fit dz/dt = f(z, t) with neural network
- Integrate forward K steps with torchdiffeq

### 4.2 K-Step Forward Simulation
1. Encode G_t to latent z_t via GNN encoder
2. Iteratively apply dynamics model: z_{t+1} = Transformer(z_{<=t})
3. Accumulate: [z_t, z_{t+1}, ..., z_{t+K}]
4. Decode each z_{t+i} to predicted graph state
5. Compute infiltration probability at each step
6. Apply exponential decay confidence weighting

### 4.3 MITRE ATT&CK Mapping — DeepPhase Architecture

**Stage 1: Rule-based Technique Detection**
- Port scan ratios → Reconnaissance (T1595)
- Unusual RDP/SMB flows → Initial Access (T1190, T1566)
- New internal connections → Lateral Movement (T1021, T1087)
- Beaconing intervals → Command & Control (T1071)
- High outbound bytes → Exfiltration (T1041)

**Stage 2: Phase Classification (DeepPhase)**
- Lightweight LSTM with cross-phase attention
- Input: technique score vector at each timestep
- Output: softmax over 14 MITRE tactics
- Achieves 89.3% F1 (Kumar et al., IEEE TDSC 2025)
- Enforces tactic dependency constraints (e.g., Exfiltration unlikely before Collection)

### 4.4 Explainability Engine (3 mechanisms)

1. **GNNExplainer** (Ying et al., NeurIPS 2019): For each flagged host, identify top-k influential flows and features
2. **Attention Rollout**: Transformer attention weights reveal which past states drove the forecast
3. **ATT&CK Rule Traceback**: Explicit mapping to MITRE technique IDs with confidence scores

---

## 5. Explainability Design

### 5.1 SHAP Values
- Train DeepExplainer on the world model
- For each prediction, compute SHAP values for each feature
- Display top-N contributing features per prediction
- Color-code: positive (increasing risk) vs negative (decreasing risk)

### 5.2 Attention Visualization (Transformer)
- Extract attention weights from the Temporal Transformer
- Visualize which time steps and features received highest attention
- Heatmap: time steps × features

---

## 6. API Design

### POST /api/v1/analyze
Upload a PCAP or CSV file for analysis.

**Response:**
```json
{
 "session_id": "uuid",
 "timestamp": "2026-09-02T10:00:00Z",
 "predictions": [
 {
 "time_window": "10:00:00 - 10:05:00",
 "infiltration_probability": 0.85,
 "predicted_stage": "Lateral Movement",
 "mitre_techniques": ["T1021", "T1087"],
 "top_features": [
 {"feature": "new_connections_rate", "shap_value": 0.34},
 {"feature": "port_scan_score", "shap_value": 0.28}
 ],
 "flagged_flows": [...]
 }
 ],
 "timeline": [...]
}
```

### GET /api/v1/status/{session_id}
Check processing status.

### GET /api/v1/results/{session_id}
Retrieve completed analysis results.

---

## 7. Performance Requirements

| Metric | Requirement |
|--------|-------------|
| Feature extraction | <5s per 100K flows |
| Model inference | <30s per 10K flows |
| End-to-end pipeline | <60s per 100MB PCAP |
| Concurrent analysis | ≥3 files simultaneously |
| Database write throughput | ≥10K flows/sec |

---

## 8. Security & Compliance

- All processing local (no data leaves the system)
- No hardcoded credentials
- Input validation for all file uploads
- Safe deserialization (no pickle for untrusted input)
- Model weights served as read-only artifacts

---

## 9. Deployment Architecture

```
Docker Compose Services:
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ FastAPI │ │ Celery │ │ Redis │
│ Server │◄─►│ Worker │◄─►│ (cache+MQ) │
│ :8000 │ │ │ │ :6379 │
└──────┬───────┘ └──────────────┘ └──────────────┘
 │
┌──────┴───────┐ ┌──────────────┐ ┌──────────────┐
│ PostgreSQL │ │ Streamlit │ │ MLflow │
│ + Timescale │ │ Dashboard │ │ (optional) │
│ :5432 │ │ :8501 │ │ :5000 │
└──────────────┘ └──────────────┘ └──────────────┘
```
