# NetSentinel AI — SIH26153

<p align="center">
  <img src="https://img.shields.io/badge/SIH-2026-blue?style=for-the-badge&logo=shield" alt="SIH 2026" />
  <img src="https://img.shields.io/badge/Organization-NTRO-red?style=for-the-badge&logo=target" alt="NTRO" />
  <img src="https://img.shields.io/badge/Category-Software-orange?style=for-the-badge" alt="Software" />
  <img src="https://img.shields.io/badge/Theme-Blockchain%20%26%20Cybersecurity-purple?style=for-the-badge&logo=lock" alt="Cybersecurity" />
  <img src="https://img.shields.io/badge/Architecture-World%20Models-emerald?style=for-the-badge" alt="World Models" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License" />
</p>

<h3 align="center">
  <b>AI-Based Network Attack Forecasting from Network Traffic Data</b>
</h3>

<p align="center">
  <i>"Don't just detect intrusions — forecast attacker progression through the kill chain before breach execution."</i>
</p>

<p align="center">
  <a href="#system-architecture">Architecture</a> •
  <a href="#attack-forecasting-workflow">Workflow</a> •
  <a href="#inference--simulation-sequence">Sequence</a> •
  <a href="#interactive-visualizations">Interactive Canvases</a> •
  <a href="#core-innovation">Core Innovation</a> •
  <a href="#tech-stack">Tech Stack</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#documentation">Docs</a>
</p>

---

## Executive Summary

Traditional Machine Learning intrusion detection systems (IDS) treat each flow in isolation and map it to a flat benign/malicious binary label. This fundamentally discards the temporal, causal, and graph topology of real-world multi-stage cyber attacks:
- The reconnaissance probes that systematically map exposed ports.
- The rhythmic SYN flags that pre-configure volumetric floods.
- The subtle inter-arrival timing variations preceding lateral pivot movements.

**NetSentinel AI** introduces **World Models** for proactive cyber defense. Instead of asking *"Is this packet malicious?"*, NetSentinel learns an internal continuous simulation of how enterprise network states evolve:

$$\mathcal{P}(S_{t+1} \mid S_t, G_t)$$

By performing **K-step forward rollouts ($K=5$)**, NetSentinel forecasts the probable attack trajectory into the future, identifying early reconnaissance and lateral access attempts before critical systems are compromised.

---

## System Architecture

The following system architecture diagram details the modular components across the telemetry ingest layer, Celery/Redis async queue, PyTorch Geometric World Model engine, FastAPI gateway, and SOC Command Center:

<p align="center">
  <a href="assets/system-architecture.html">
    <img src="assets/system-architecture.png" alt="NetSentinel AI System Architecture" width="100%" />
  </a>
</p>

<p align="center">
  <b>[ 🌐 <a href="assets/system-architecture.html">Open Interactive Architecture Canvas</a> ]</b> &nbsp;|&nbsp; <b>[ 📐 <a href="assets/system-architecture.svg">Raw Vector SVG</a> ]</b>
</p>

> 💡 **Interactive Canvas Features:** Full desktop reader mode, pan/zoom, dark/light theme switching, guided views, relation highlighting, and WebM/PNG exports.

### Key Architectural Pillars:
1. **Air-Gapped Sovereign Deployment**: 100% offline execution without cloud APIs or third-party telemetry dependencies, purpose-built for **National Technical Research Organisation (NTRO)** and Critical Information Infrastructure (CII).
2. **Hybrid Graph + Recurrent Modeling**: Temporal Graph Attention (TGAT) preserves host-to-host causal communication structure while EvolveGCN tracks temporal state progression.
3. **Deep Explainability**: Seamlessly couples model dynamics with **SHAP DeepExplainer** and **Captum** attention matrices so SOC analysts see the exact top-contributing features for every forecasted risk score.

---

## Attack Forecasting Workflow

The end-to-end operational pipeline from raw PCAP/NetFlow ingestion to proactive firewall/ACL quarantine:

<p align="center">
  <a href="assets/attack-forecasting-flow.html">
    <img src="assets/attack-forecasting-flow.png" alt="NetSentinel AI Attack Forecasting Flow" width="100%" />
  </a>
</p>

<p align="center">
  <b>[ 🌐 <a href="assets/attack-forecasting-flow.html">Open Interactive Workflow Canvas</a> ]</b> &nbsp;|&nbsp; <b>[ 📐 <a href="assets/attack-forecasting-flow.svg">Raw Vector SVG</a> ]</b>
</p>

> 💡 **Interactive Canvas Features:** Swimlane isolation, phase highlights, and step-by-step state verification.

### Workflow Phases:
- **Phase 1: Ingestion & Feature Engineering**: Zeek and CICFlowMeter extract 31 flow-level and packet-level features over continuous 60-second sliding windows.
- **Phase 2: World Model Simulation**: Normalized 32D state vectors $S_t$ and graph snapshots $G_t$ are fed into the simulator, computing probability distributions over $S_{t+1} \dots S_{t+5}$.
- **Phase 3: MITRE Mapping & Attribution**: Forecasted states are categorized across ATT&CK enterprise tactics (**Reconnaissance $\rightarrow$ Initial Access $\rightarrow$ Lateral Movement $\rightarrow$ C2 $\rightarrow$ Exfiltration**).
- **Phase 4: Triage & Automated Quarantine**: High-risk trajectory warnings ($P > 0.70$) trigger instant alerts and automated SDN containment rules.

---

## Inference & Simulation Sequence

The exact message exchange protocol between SOC analysts, FastAPI gateway, Celery task broker, the World Model simulator, and TimescaleDB:

<p align="center">
  <a href="assets/inference-sequence.html">
    <img src="assets/inference-sequence.png" alt="NetSentinel AI Inference Sequence" width="100%" />
  </a>
</p>

<p align="center">
  <b>[ 🌐 <a href="assets/inference-sequence.html">Open Interactive Sequence Canvas</a> ]</b> &nbsp;|&nbsp; <b>[ 📐 <a href="assets/inference-sequence.svg">Raw Vector SVG</a> ]</b>
</p>

> 💡 **Interactive Canvas Features:** Timeline scrubbing, message tracing, and asynchronous activation inspection.

---

## Interactive Visualizations

All system diagrams are compiled using the **Archify** engine with zero external runtime dependencies:

| Diagram | Type | Interactive Canvas | High-Res PNG | Standalone Vector |
|---|---|---|---|---|
| **System Architecture** | Component Topology | [Interactive HTML](assets/system-architecture.html) | [system-architecture.png](assets/system-architecture.png) | [system-architecture.svg](assets/system-architecture.svg) |
| **Forecasting Workflow** | Multi-Lane Workflow | [Interactive HTML](assets/attack-forecasting-flow.html) | [attack-forecasting-flow.png](assets/attack-forecasting-flow.png) | [attack-forecasting-flow.svg](assets/attack-forecasting-flow.svg) |
| **Inference Sequence** | API & Async Protocol | [Interactive HTML](assets/inference-sequence.html) | [inference-sequence.png](assets/inference-sequence.png) | [inference-sequence.svg](assets/inference-sequence.svg) |

---

## Core Innovation

Traditional IDS uses static classification: $y = f(x)$. NetSentinel AI uses **forward state modeling**:

```
           Observed Network State (t)
                       │
                       ▼
           ┌───────────────────────┐
           │   TGAT + EvolveGCN    │ ─── State Dynamics Learner
           └───────────────────────┘
                       │
       ┌───────────────┼───────────────┐
       ▼               ▼               ▼
Rollout Step 1   Rollout Step 2  Rollout Step K
   P(S_{t+1})      P(S_{t+2})      P(S_{t+K})
       │               │               │
       └───────────────┼───────────────┘
                       ▼
     Predicted Infiltration Probability
     + MITRE ATT&CK Stage (TA0001 - TA0010)
     + SHAP Feature Attribution Vector
```

---

## Tech Stack

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| **Deep Learning & World Model** | PyTorch + PyTorch Geometric | `2.x` | TGAT graph dynamics, EvolveGCN forward simulator |
| **Feature Extraction** | Zeek + CICFlowMeter + Scapy | `Latest` | 31 flow-level & packet-level statistical features |
| **Explainability** | SHAP + Captum | `Latest` | Feature attribution & attention matrix visualization |
| **Backend API Gateway** | FastAPI + Uvicorn | `0.110+` | REST API, SSE & WebSocket event streaming |
| **Task Queue & Caching** | Celery + Redis | `7.x / 5.x` | Asynchronous PCAP batch processing |
| **Time-Series Database** | PostgreSQL + TimescaleDB | `16 / 2.x` | Scalable hypertables for flow records & forecasts |
| **SOC Command Dashboard** | Streamlit + Plotly + vis.js | `Latest` | Real-time threat gauge, topology map, probability curves |
| **Containerization & CI** | Docker + Docker Compose | `24+` | Fully reproducible offline environment |

---

## Quick Start

### 1. Clone & Configure

```bash
git clone https://github.com/Subhadip-Paul2006/GoromMasla.git
cd GoromMasla
cp .env.example .env
```

### 2. Launch with Docker Compose

```bash
docker compose up --build -d
```

### 3. Access Services

- 🖥️ **SOC Command Dashboard**: [http://localhost:8501](http://localhost:8501)
- ⚡ **FastAPI REST Gateway**: [http://localhost:8000](http://localhost:8000)
- 📖 **Interactive Swagger API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- 📊 **TimescaleDB Instance**: `localhost:5432`

---

## Benchmark Targets

| Metric | Baseline (Logistic Regression) | NetSentinel AI (World Model) | SIH Target |
|--------|--------------------------------|------------------------------|------------|
| **F1-Score** | 0.82 | **0.94** | $\ge 5\%$ over baseline |
| **Attack Stage Accuracy** | 58% | **84%** | $\ge 70\%$ |
| **False Positive Rate** | 14.2% | **3.8%** | $< 10\%$ |
| **Inference Latency** | 45s (10k flows) | **8.4s (10k flows)** | $< 30$s |
| **Forecast Horizon** | 0 steps (Reactive) | **5 steps (Predictive)** | $K \ge 3$ |

---

## Documentation Index

Explore our comprehensive technical specifications and engineering guides:

- 📑 [01 — Project Brief](docs/01-project-brief.md)
- 📋 [02 — Product Requirements Document (PRD)](docs/02-prd.md)
- 📐 [03 — Technical Requirements Document (TRD)](docs/03-trd.md)
- 🎨 [04 — UI/UX Command Center Design](docs/04-uiux.md)
- ⚙️ [05 — Backend Architecture](docs/05-backend.md)
- 🗄️ [06 — Database & Data Design Schema](docs/06-schema.md)
- 🔄 [07 — Application Flow & User Journey](docs/07-app-flow.md)
- 🧪 [08 — Testing & Verification Strategy](docs/08-testing.md)
- 🚀 [09 — Sovereign Deployment Guide](docs/09-deployment.md)
- 🤝 [10 — Contributing Standards](docs/10-contributing.md)
- 📜 [11 — Changelog](docs/11-changelog.md)

---

<p align="center">
  <sub>Smart India Hackathon 2026 • Problem ID: SIH26153 • National Technical Research Organisation (NTRO)</sub>
  <br/>
  <b>"Predict the attack, before it predicts you."</b>
</p>
