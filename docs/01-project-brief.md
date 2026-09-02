# Project Brief

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## Problem Summary

Build an AI system that learns network behavior from traffic telemetry, anticipates attacker progression using **World Models**, and supports proactive cyber defense. The system should predict the likelihood and progression of malicious activity before compromise is completed.

### Core Innovation
Traditional ML classifiers treat each network flow in isolation. This project uses **World Models** — AI architectures that learn an internal causal simulation of how network states evolve — enabling forward simulation to predict attack progression before the kill chain completes.

### Key Requirements
1. Ingest network traffic (NetFlow/IPFIX + PCAP)
2. Extract flow-level and packet-level features
3. Learn state-transition dynamics P(S_{t+1} | S_t) using LSTM/Transformer/GNN
4. K-step forward simulation for infiltration prediction
5. Map predictions to MITRE ATT&CK stages
6. Explainability via SHAP values or attention mechanisms
7. Fully offline, no cloud API dependencies
8. Benchmark against logistic regression baseline

### Deliverables
- Source Code (GitHub)
- README with Setup Instructions
- Architecture Document (Max 2 Pages)
- Demo Video (Max 2 Minutes)
- Technical Presentation (Max 5 Slides)

### Deadline
20 September 2026

---

## Research Summary

### Recommended Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Feature Extraction | Zeek + CICFlowMeter + Scapy | Parse PCAP/NetFlow, extract features |
| ML Framework | PyTorch + PyTorch Geometric | World model training (LSTM, Transformer, GNN) |
| Explainability | SHAP + Captum | Feature attribution, attention visualization |
| Backend API | FastAPI | REST API for inference pipeline |
| Frontend Dashboard | Streamlit | Demo interface (PCAP/CSV input → predictions) |
| Time-Series DB | InfluxDB / TimescaleDB | Store flow records and predictions |
| Message Queue | Redis + Celery | Async processing of PCAP files |
| Containerization | Docker + Docker Compose | Reproducible deployment |

### Open-Source Datasets
- CIC-IDS2017 / CIC-IDS2018
- UNSW-NB15
- CTU-13
- CICIoT2023
- LANL Authentication Dataset
- DARPA Intrusion Detection datasets

### Knowledge Bases
- MITRE ATT&CK (attack stage mapping)
- CAPEC (attack patterns)
- CVE/NVD (vulnerability database)

### Key GitHub Projects for Reference
- [nfstream](https://github.com/nfstream/nfstream) — Python-native live/offline PCAP/NetFlow ingestion
- [CICFlowMeter](https://github.com/ahlashkari/CICFlowMeter) — 84 flow features, standard for IDS ML
- [Zeek](https://github.com/zeek/zeek) — Scriptable network security monitor
- [PyTorch Geometric](https://github.com/pyg-team/pytorch_geometric) — GNN library
- [DGL](https://github.com/dmlc/dgl) — Deep Graph Library (alternative to PyG)
- [SHAP](https://github.com/shap/shap) — Model-agnostic explainability
- [Captum](https://github.com/pytorch/captum) — PyTorch attribution library
- [mitreattack-python](https://github.com/mitre-attack/mitreattack-python) — MITRE ATT&CK STIX data
- [NetFound](https://github.com/NetScript/NetFound) — Foundation model for network traffic representation
- [Streamlit](https://github.com/streamlit/streamlit) — Dashboard framework
- [ATT&CK Navigator](https://github.com/mitre-attack/attack-navigator) — MITRE ATT&CK visualization
