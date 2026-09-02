# NetSentinel AI — SIH26153

## AI based Network Attack Forecasting from Network Traffic Data

**Smart India Hackathon 2026 | National Technical Research Organisation (NTRO)**

---

## Problem Statement

**ID:** SIH26153
**Organization:** National Technical Research Organisation (NTRO)
**Category:** Software
**Theme:** Blockchain & Cybersecurity
**Deadline:** 20 September 2026

Traditional ML classifiers for network intrusion detection treat each flow in isolation and map it to a binary benign/malicious label. This discards the temporal and causal structure of an infiltration — the sequence in which ports are probed, the pattern in which SYN flags precede ACK floods, the inter-arrival timing of reconnaissance packets before lateral movement begins.

This project uses **World Models** — AI architectures that learn an internal causal simulation of how network states evolve — enabling **forward simulation** to predict attack progression before the kill chain completes.

### Core Innovation: P(S_{t+1} | S_t)

Instead of classifying traffic, our system learns the transition dynamics: given the current observed network state, what is the probability distribution over future states? This enables rolling out K steps ahead and identifying whether the current trajectory converges to an infiltration state.

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Feature Extraction | Zeek + CICFlowMeter + Scapy | Parse PCAP/NetFlow, extract features |
| ML Framework | PyTorch + PyTorch Geometric | World model training & inference |
| Model Options | LSTM / Temporal Transformer / GNN | State transition dynamics |
| Explainability | SHAP + Captum | Feature attribution |
| Backend API | FastAPI | REST API for pipeline |
| Dashboard | Streamlit | Demo interface |
| Database | PostgreSQL + TimescaleDB | Time-series flow data |
| Queue | Celery + Redis | Async processing |

---

## Quick Start

```bash
git clone https://github.com/<username>/netsentinel-ai.git
cd netsentinel-ai
cp .env.example .env
docker compose up --build
```

- Dashboard: http://localhost:8501
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Documentation

- [Project Brief](docs/01-project-brief.md)
- [PRD](docs/02-prd.md)
- [TRD](docs/03-trd.md)
- [UI/UX Design](docs/04-uiux.md)
- [Backend Architecture](docs/05-backend.md)
- [Database Schema](docs/06-schema.md)
- [App Flow](docs/07-app-flow.md)
- [Testing Strategy](docs/08-testing.md)
- [Deployment Guide](docs/09-deployment.md)

---

> **"Predict the attack, before it predicts you."**
