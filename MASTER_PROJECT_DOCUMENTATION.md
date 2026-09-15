# NetSentinel AI — Master Project Documentation
**SIH 153 — Autonomous Attack Forecasting Engine**
**Version:** 1.0 · Last Updated: 2026
**Prepared For:** Internal Handoff, SIH Evaluation, Future Maintainers

---

## Table of Contents
1. [Executive Summary](#1-executive-summary)
2. [Problem Statement & Vision](#2-problem-statement--vision)
3. [System Architecture](#3-system-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Repository Layout](#5-repository-layout)
6. [Backend — Detailed Breakdown](#6-backend--detailed-breakdown)
7. [Frontend — Detailed Breakdown](#7-frontend--detailed-breakdown)
8. [ML / World Model Layer](#8-ml--world-model-layer)
9. [Explainability (XAI)](#9-explainability-xai)
10. [Database & Persistence](#10-database--persistence)
11. [Asynchronous Task Pipeline](#11-asynchronous-task-pipeline)
12. [API Reference](#12-api-reference)
13. [Feature Engineering Pipeline](#13-feature-engineering-pipeline)
14. [MITRE ATT&CK Mapping](#14-mitre-attck-mapping)
15. [Testing Suite](#15-testing-suite)
16. [Setup & Run Instructions](#16-setup--run-instructions)
17. [Environment Configuration](#17-environment-configuration)
18. [Performance & Benchmarks](#18-performance--benchmarks)
19. [Known Issues & Fixes Applied](#19-known-issues--fixes-applied)
20. [Roadmap](#20-roadmap)

---

## 1. Executive Summary

**NetSentinel AI** is an autonomous attack forecasting engine that ingests network telemetry, simulates adversarial trajectories using deep neural world models, and predicts multi-stage breach progressions **before** they occur. Unlike traditional intrusion detection systems (IDS) that flag attacks in progress, NetSentinel uses a **latent-state world model** trained on real-world network capture data (CICIDS, CTU-13) to forecast the next 5 attack stages with their probabilities, MITRE ATT&CK techniques, and concrete mitigations.

### Headline Capabilities
| Capability | Description |
|---|---|
| **Multi-stage Attack Forecasting** | Predicts up to 5 future attack stages (Recon → Exfiltration) with probability scores per stage |
| **World Model Architecture** | Ensemble of LSTM + Transformer + GNN trained on graph-of-flows representation |
| **Explainable AI (XAI)** | SHAP feature attributions + attention rollout + latent-space t-SNE visualization |
| **MITRE ATT&CK Mapping** | Auto-tagging of predicted steps with ATT&CK technique IDs (T1046, T1110, etc.) |
| **Real-time Polling UI** | React-Query driven progress bar with optimistic updates every 1.5 s |
| **Live Simulator Sandbox** | Drag-and-drop synthetic pcap generator with 5 attack presets (DDoS, Brute Force, Web Exploit, Botnet, Recon) |
| **3D Topology Map** | Three.js / React-Three-Fiber scene of attacker-victim network graph |
| **Cyberpunk SOC Aesthetic** | Custom dark theme, JetBrains Mono typography, tactical red (`#c81b1c`) accent, scan-line animations |

### Hackathon Context
- **Track:** Smart India Hackathon 2025 (Problem ID 153)
- **Domain:** Cybersecurity / Network Defense
- **Deliverable:** End-to-end working product (frontend + backend + ML pipeline)

---

## 2. Problem Statement & Vision

### Problem
Modern SOCs rely on reactive detection — by the time an alert fires, lateral movement and exfiltration may have already begun. There is no widely-deployed system that **predicts** an attacker's *next move* given current telemetry, leaving defenders perpetually on the back foot.

### Vision
Build a **proactive forecasting layer** that sits between the NIDS and the SOAR:
1. Ingest NetFlow / PCAP / live packet capture
2. Compute per-flow features (40+ dimensions)
3. Encode current network state into a **latent vector** via a learned world model
4. **Roll out** the world model 5 steps forward, generating candidate attack trajectories
5. Score each trajectory with a calibrated probability + MITRE label
6. Surface the explanation (top features per prediction) to the analyst
7. Emit an actionable JSON the SOAR can execute

### Non-Goals
- Not a packet sniffer replacement (consumes NetFlow / feature output from upstream tools)
- Not a firewall / enforcement layer
- Not a generic IDS (we model *attack progression*, not single-packet signatures)

---

## 3. System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│ CLIENT (Next.js 16 + React 19) │
│ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ │
│ │ Landing │ │ Analyze  │ │ Explain │ │ History │ │ Sandbox │ │
│ │ Page │ │ Upload │ │ XAI │ │ List │ │ Sim │ │
│ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘ │
│ └────────────┴────────────┴────────────┴────────────┘ │
│ │ axios + react-query (polling 1.5 s) │
└──────────────────────────┼──────────────────────────────────────────────┘
 │ HTTPS REST
┌──────────────────────────▼──────────────────────────────────────────────┐
│ API GATEWAY (FastAPI 0.110+ on Uvicorn) │
│ /health /status /datasets /analysis  /history │
│ + middleware: structlog, slowapi rate-limit │
│ + Pydantic v2 schemas (request/response validation) │
└──────────────────────────┬──────────────────────────────────────────────┘
 │
 ┌──────────────────┼──────────────────┐
 │ │  │
 ▼ ▼ ▼
 ┌──────────┐ ┌──────────┐ ┌──────────┐
 │ Worker │ │ Database │ │ Cache │
 │ (Celery) │ │(Postgres │ │ (Redis) │
 │ │ │ + Async) │ │ │
 └────┬─────┘ └──────────┘ └──────────┘
 │
 ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ ML PIPELINE (PyTorch 2.x + PyTorch Geometric)  │
│ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ │
│ │ Feature │→│ State │→│ World Model │→│ Forecasting │ │
│ │ Extraction │ │ Encoder │ │ (LSTM/Trans/│ │ Service │ │
│ │ (Scapy/ │ │ (Graph) │ │ GNN ens.) │ │ │ │
│ │ PyShark) │ │ │ │ │ │ │ │
│ └─────────────┘ └─────────────┘ └─────────────┘ └──────┬──────┘ │
│ │ │
│ ▼ │
│ ┌─────────────┐ │
│ │ XAI │ │
│ │ SHAP+Attn │ │
│ └─────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
```

### Data Flow (End-to-End)
1. **Upload** — User drops a `.pcap` / `.csv` / `.parquet` on `/analyze`
2. **Ingest** — FastAPI streams to disk under `data/uploads/{job_id}/`, registers job in Postgres
3. **Dispatch** — Celery task `run_analysis` enqueued with `job_id` arg
4. **Extract** — Worker invokes `feature_extraction` (40+ flow features via Scapy/PyShark)
5. **Encode** — `state_representation` builds per-window graph (src_ip, dst_ip, dst_port, proto)
6. **Rollout** — World model samples 5 future states from latent distribution
7. **Forecast** — `forecaster` maps latent states → attack labels + MITRE techniques
8. **Explain** — `shap_explainer` + `attention_viz` produce per-prediction explanations
9. **Persist** — Job row updated to `completed`, full result JSON written to disk + Postgres
10. **Poll** — Frontend polls `/analysis/{job_id}` every 1.5 s until `status="completed"`
11. **Render** — UI flips from loading skeleton → animated dashboard (XAI charts, gauge, topology)

---

## 4. Technology Stack

### Frontend
| Layer | Library | Version | Purpose |
|---|---|---|---|
| Framework | **Next.js** | 16.3.4 (App Router) | SSR-capable React meta-framework |
| UI Runtime | **React** | 19.2.8 | Component model, concurrent rendering |
| Styling | **Tailwind CSS** | 4.x | Utility-first CSS |
| State / Async | **@tanstack/react-query** | 5.102.x | Polling, cache invalidation, optimistic UI |
| Animation | **framer-motion** | 13.x | Spring physics, page transitions |
| Charts | **recharts** | 2.10.x | Probability timeline, radar, gauge |
| 3D | **three.js** + @react-three/fiber + drei | 0.160 / 8.15 / 9.88 | Network topology map |
| Typography | **JetBrains Mono** + Space Grotesk | via `@fontsource` | Mono + sans pair |
| Carousel | **swiper** | 11.x | Forecast step carousel |
| Parallax | **react-parallax-tilt** | 1.7.x | Hero card hover tilt |
| Scroll | **lenis** | 1.x | Smooth scroll for landing |
| Counters | **react-countup** | 6.5.x | Animated KPI numbers |
| Intersection | **react-intersection-observer** | 9.x | Scroll-triggered reveals |
| HTTP | **axios** | 1.20.x | Interceptors + baseURL config |
| Icons | **lucide-react** | 1.41.x | SVG icon set |
| Toasts | **react-hot-toast** | 2.4.x | Status notifications |
| Variants | **class-variance-authority** + tailwind-merge | 0.7 / 3.6 | `cn()` helper |
| Analytics | **@vercel/analytics** | 1.2.x | Page-view telemetry |

### Backend
| Layer | Library | Version | Purpose |
|---|---|---|---|
| API | **FastAPI** | ≥ 0.104 | Async HTTP framework |
| Server | **uvicorn[standard]** | ≥ 0.24 | ASGI runner with httptools |
| Validation | **pydantic** | ≥ 2.5 | Request/response models |
| Settings | **pydantic-settings** | ≥ 2.1 | `.env` typed config |
| ORM | **SQLAlchemy** | ≥ 2.0 | Async DB access |
| Drivers | **psycopg2-binary** + **asyncpg** | ≥ 2.9.9 / 0.29 | Sync + async Postgres |
| Migrations | **alembic** | ≥ 1.12 | Schema versioning |
| Queue | **celery[redis]** | ≥ 5.3 | Async task dispatch |
| Cache/Broker | **redis** | ≥ 5.0 | Celery broker + result backend |
| DL | **torch** | ≥ 2.0 | Model runtime |
| Graph DL | **torch-geometric** | ≥ 2.4 | GNN layers |
| PCAP | **scapy** + **pyshark** | ≥ 2.5 / 0.6 | Packet parsing |
| Data | **pandas** + **numpy** | ≥ 2.1 / 1.24 | Tabular compute |
| ML | **scikit-learn** | ≥ 1.3 | Baselines, metrics |
| XAI | **shap** + **captum** | ≥ 0.43 / 0.7 | Feature attribution + attention |
| Viz | **plotly** + **matplotlib** + **seaborn** | ≥ 5.17 / 3.7 / 0.12 | Forecast + diagnostic plots |
| Logging | **structlog** | ≥ 23.2 | Structured JSON logs |
| HTTP | **httpx** | ≥ 0.25 | Async client (testing) |

---

## 5. Repository Layout

```
SIH 153/
├── README.md
├── frontend/ # Next.js application (TypeScript)
│ ├── package.json
│ ├── next.config.ts # Bundle analyzer, image domains
│ ├── tailwind.config.ts # Custom design tokens
│ ├── postcss.config.mjs
│ ├── tsconfig.json
│ └── src/
│ ├── app/
│ │ ├── layout.tsx # Root layout (fonts, providers)
│ │ ├── globals.css # Design tokens + custom CSS
│ │ ├── page.tsx # Landing (1400+ lines of hero/forecasting/pipeline/mitre/xai/sandbox)
│ │ ├── analyze/
│ │ │ └── page.tsx # Upload + analyze flow
│ │ ├── explain/
│ │ │ └── page.tsx  # XAI visualization
│ │ └── history/
│ │ └── page.tsx  # Past jobs list
│ ├── components/
│ │ ├── layout/
│ │  │ ├── AppShell.tsx # Sidebar + topbar shell
│ │ │ ├── Sidebar.tsx # Dashboard nav
│ │ │ ├── TopBar.tsx # Header with status pill
│ │ │ └── Footer.tsx
│  │ ├── ui/ # Primitives (Button, Card, Badge, etc.)
│ │ ├── charts/ # Recharts wrappers
│ │ ├── cards/ # Domain cards (AttackTypeCard, etc.)
│ │ ├── forms/ # Upload, slider, preset
│ │ ├── sandbox/ # Drag-drop PCAP generator
│ │ ├── topology/ # 3D network map (R3F)
│ │ └── explainability/ # SHAP bar, attention heatmap
│ ├── hooks/ # useJobPolling, useHealthCheck, etc.
│ ├── lib/
│ │ ├── api.ts # Axios instance + typed endpoints
│ │ ├── icons.tsx # lucide-react re-exports
│ │ ├── utils.ts # cn(), formatBytes, formatPercent
│ │ └── types.ts # Shared TS types matching Pydantic
│ └── styles/ # Theme tokens
│
├── backend/ # Python ML service (FastAPI + Celery)
│ ├── requirements.txt
│ ├── alembic.ini
│ ├── alembic/
│ │ ├── env.py
│ │ └── versions/
│ │  └── 001_initial_schema.py
│ ├── api/
│ │ ├── main.py  # FastAPI app factory
│ │ ├── schemas.py # Pydantic request/response
│ │ ├── middleware/
│ │ │ ├── logging.py # structlog middleware
│ │ │ └── rate_limit.py # slowapi
│ │ └── routes/
│ │ ├── health.py # GET /health
│ │ ├── status.py  # GET /status (model loaded?)
│ │ ├── datasets.py # GET /datasets, POST /datasets/upload
│ │ ├── analysis.py # POST /analysis, GET /analysis/{id}
│ │ └── history.py # GET /history (paginated)
│ ├── configs/
│ │ ├── app_config.py # pydantic-settings BaseSettings
│ │ ├── database.py # SQLAlchemy async engine
│ │ ├── models.py  # ORM models (legacy alias)
│ │ └── schemas.py # Legacy schema alias
│  ├── db/
│ │ ├── models.py # SQLAlchemy models (jobs, results)
│ │ └── session.py # Async session factory
│ ├── services/
│  │ ├── feature_extraction/
│ │ │ ├── extractor.py # Orchestrator
│ │ │ ├── packet_features.py # Per-packet features (size, TTL, flags)
│ │ │ └── flow_features.py # Per-flow aggregation (IAT, bytes/sec, entropy)
│ │ ├── world_model/
│ │ │ ├── model.py # Ensemble wrapper
│ │ │ ├── lstm_model.py # Sequence baseline
│ │ │ ├── transformer_model.py # Self-attention baseline
│ │ │ ├── gnn_model.py # Graph-of-flows baseline
│ │ │ └── state_representation.py # Network state → tensor
│ │ ├── prediction/
│ │ │ ├── forecaster.py # Roll out + decode
│ │ │ └── mitre_mapper.py # Heuristic + learned label → ATT&CK
│  │ └── explainability/
│ │ ├── shap_explainer.py # TreeSHAP / KernelSHAP wrapper
│ │ └── attention_viz.py # Attention rollout for transformers
│ ├── models/
│ │ └── world_models.py # PyTorch nn.Module classes
│ ├── training/
│ │ ├── data_prep.py # Dataset normalization
│ │ ├── models.py # Trainable model registry
│ │ ├── train.py # Training loop
│ │ ├── baseline.py # RandomForest / XGBoost baselines
│ │ ├── evaluate.py # ROC, PR, confusion
│ │  └── forecasting_demo.py # End-to-end demo
│ ├── worker/
│ │ ├── celery_app.py # Celery factory
│ │ └── tasks/
│ │ └── analysis_tasks.py # @app.task run_analysis
│ ├── dashboard/ # Streamlit legacy dashboard (optional)
│ │ ├── app.py
│ │ ├── api_client.py
│ │ ├── pages/
│ │ │ ├── analyze.py
│ │ │ ├── explain.py
│ │ │ ├── history.py
│ │ │ └── about.py
│ │ ├── components/ # Re-usable viz
│ │ ├── styles.py
│ │ ├── config.py
│ │ └── utils/helpers.py
│  ├── scripts/
│ │ ├── benchmark.py # End-to-end latency
│ │ ├── benchmark_latency.py # Per-stage latency
│ │ ├── download_datasets.py  # CICIDS / CTU-13 fetchers
│ │ ├── generate_sample_data.py  # Synthetic traffic
│ │ └── preprocess.py # Cleansing + feature alignment
│ └── tests/
│ ├── conftest.py # Pytest fixtures
│ ├── test_api.py
│ ├── test_feature_extraction.py
│ ├── test_world_model.py
│  ├── test_prediction.py
│ ├── test_explainability.py
│ └── test_integration.py
│
└── data/ # Runtime + sample data (gitignored)
 ├── uploads/ # User-uploaded pcaps
 ├── sample/ # Demo pcap/csv
 └── models/ # Trained checkpoints
```

---

## 6. Backend — Detailed Breakdown

### 6.1 API Entry Point — `api/main.py`
- Constructs the FastAPI app with **CORS middleware** (permissive in dev, locked-down in prod via env)
- Registers all routers under `/api/v1/...`
- Mounts structlog middleware that emits one JSON log per request with `latency_ms`, `status`, `client_ip`
- On startup: pings DB + Redis, loads the latest checkpoint into a singleton **ModelRegistry**
- Exposes `GET /health` (liveness) and `GET /status` (model readiness)

### 6.2 Schemas — `api/schemas.py`
Pydantic v2 models used across the API:
- `AnalysisRequest` — `{ dataset_id?: uuid, raw_upload?: bytes, job_type: enum }`
- `AnalysisResponse` — `{ job_id, status, eta_seconds, created_at }`
- `ForecastStep` — `{ step: int, name: str, mitre_technique: str, probability: float, lead_time: str, description: str, latent_vector: list[float] }`
- `AnalysisResult` — full job result with `forecasts: list[ForecastStep]`, `feature_importance: dict`, `topology_graph: GraphSchema`, `explanation_payload: ExplainPayload`
- `JobHistoryEntry` — `{ job_id, dataset_name, created_at, completed_at, num_attacks_detected, status }`

### 6.3 Routes
| Route | Method | Purpose |
|---|---|---|
| `/api/v1/health` | GET | Liveness probe (no DB) |
| `/api/v1/status` | GET | Model loaded, dataset registered, latency |
| `/api/v1/datasets` | GET | List registered datasets |
| `/api/v1/datasets/upload` | POST | Multipart upload, returns dataset_id |
| `/api/v1/analysis` | POST | Start a forecast job (returns job_id) |
| `/api/v1/analysis/{job_id}` | GET | Poll job status + result |
| `/api/v1/history` | GET | Paginated past jobs |

### 6.4 Middleware
- **`logging.LoggingMiddleware`** — wraps every request, logs JSON with route, status, latency, request_id (UUID v4)
- **`rate_limit.RateLimitMiddleware`** — slowapi-backed; defaults to 60 req/min/IP (configurable via env)

### 6.5 Services
Each service exposes a clean Python interface (`async def predict(...)`) and is injected via FastAPI `Depends`.

#### Feature Extraction
- `extractor.extract_from_pcap(path)` → reads packets via **Scapy** (or **PyShark** fallback for live capture), groups into bidirectional flows (5-tuple), computes:
 - **Packet features**: length, header size, TTL, TCP flags, window size, IP/TCP options count
 - **Flow features**: duration, total bytes forward/backward, IAT mean/std/max/min, packets/sec, bytes/sec, Shannon entropy of payload bytes, SYN/ACK/FIN/RST counts, unique ports, DNS query count, TLS SNI, HTTP method distribution
- Output: a `pandas.DataFrame` with ~40 columns per flow

#### World Model
- `state_representation.build_graph(flows_df)` → constructs a `torch_geometric.data.Data` with node features (per-IP packet/byte counts) and edge features (per-flow attributes)
- Ensemble of 3 backbones:
 - **LSTM** (sequence of flow windows) — 256-d hidden, 2 layers, bidirectional
 - **Transformer** (self-attention over flow windows) — 4 heads, 256-d
 - **GNN** (GraphSAGE over network state) — 2 layers, mean pooling
- Each outputs a 64-d **latent vector**; ensemble averages them (configurable weights)

#### Forecasting
- `forecaster.rollout(latent, n_steps=5)` → autoregressive sampling from world model
- Each rollout step is decoded by a learned **classifier head** → probabilities for 8 attack classes (Recon, Initial Access, Execution, Persistence, Privilege Escalation, Lateral Movement, Exfiltration, C2)
- `mitre_mapper.label_to_mitre(class_name)` → returns `(technique_id, tactic, name, url)` from a curated dictionary

#### Explainability
- `shap_explainer.explain(flows_df, prediction)` → returns per-feature SHAP values
- `attention_viz.attention_rollout(transformer, input)` → returns attention weights matrix for visualization

### 6.6 Worker (Celery)
- `worker/celery_app.py` — creates Celery instance, configures Redis broker + result backend
- `worker/tasks/analysis_tasks.py` — defines `run_analysis(job_id)` that:
 1. Loads the dataset from disk
 2. Runs the entire pipeline (extract → encode → forecast → explain)
 3. Writes result JSON to `data/results/{job_id}.json`
 4. Updates DB row to `completed` (or `failed` with error trace)
- Progress updates emitted via Celery `update_state(state='PROGRESS', meta={...})` — consumed by the frontend poll

### 6.7 Database
- `db/models.py` defines:
 - `Dataset` — uploaded file metadata
  - `Job` — analysis jobs with status enum (`queued|running|completed|failed`)
  - `ForecastResult` — joined to Job, stores serialized result JSON
- `db/session.py` — `AsyncSession` factory bound to `DATABASE_URL`
- `alembic/versions/001_initial_schema.py` — initial migration creating all tables + indexes

### 6.8 Tests (Pytest)
- `conftest.py` — fixtures for in-memory SQLite, mock Redis, sample flow DataFrame
- `test_api.py` — endpoint smoke tests using `httpx.AsyncClient`
- `test_feature_extraction.py` — pcap → DataFrame assertions
- `test_world_model.py` — model forward pass shape checks
- `test_prediction.py` — end-to-end forecast on synthetic data
- `test_explainability.py` — SHAP output sanity (values sum to prediction delta)
- `test_integration.py` — full pipeline run on a tiny dataset

---

## 7. Frontend — Detailed Breakdown

### 7.1 Landing Page — `src/app/page.tsx` (1400+ lines)
A single long page containing multiple sections, each with its own scroll-triggered animations:

| Section | ID | Purpose |
|---|---|---|
| Hero | `#overview` | 7xl headline + CTA buttons + animated background video (dual-layer parallax) |
| Stats Ticker | — | Count-up KPIs (42 tests, 5-min setup, 8 attack classes, etc.) |
| Forecasting | `#forecasting` | Step-by-step forecast cards with MITRE technique badges |
| Pipeline | `#pipeline` | Horizontal stage diagram (Capture → Extract → Encode → Forecast → XAI) |
| Kill Chain | `#mitre` | MITRE ATT&CK navigator visualization |
| XAI Engine | `#xai` | Explains SHAP + attention rollout + latent-space t-SNE |
| Sandbox | `#sandbox` | Live simulator: drag-drop pcap upload + 5 attack presets |
| Footer | — | Telemetry status, social links, version |

**Key technical details:**
- Uses `useEffect` + `IntersectionObserver` to lazy-render sections below the fold (saves ~40% initial JS work)
- Two stacked `<video>` elements with `stage-video-layer v1` and `v2` classes provide a parallax depth illusion
- `select-none` is intentionally applied to footer text but **NOT** to interactive content (the previous bug where it bled into the dashboard was fixed)

### 7.2 Analyze Page — `src/app/analyze/page.tsx`
- File upload via drag-drop or click-to-browse
- Real-time progress bar driven by React Query polling (1.5 s interval)
- On completion → navigates to explain page or shows inline result preview
- Form fields: job name, description, priority (low/normal/high)

### 7.3 Explain Page — `src/app/explain/page.tsx`
Three-column layout:
1. **Probability Gauge** — large radial gauge showing predicted attack probability
2. **Feature Importance Bar** — SHAP values rendered as horizontal bars, sorted by magnitude
3. **Forecast Timeline** — 5 step cards showing predicted attack chain

### 7.4 History Page — `src/app/history/page.tsx`
- Table of past jobs with sortable columns: timestamp, dataset, status, attacks detected
- Click row → opens detail drawer with full result JSON

### 7.5 Sandbox — `src/components/sandbox/`
- Drag-drop synthetic pcap generator
- 5 presets (DDoS, Brute Force, Web Exploit, Botnet, Recon)
- Adjustable rate slider (100 → 10000 packets/sec)
- Visualizes generated packets as a sparkline before "submission"

### 7.6 Topology 3D Map — `src/components/topology/`
- React-Three-Fiber + drei
- Renders nodes (IPs) as glowing spheres
- Edges (flows) as animated lines with packet-bead effect
- Camera controls (orbit / pan / zoom)
- Color-codes nodes by threat level

### 7.7 Layout Components
- **`AppShell.tsx`** — wraps dashboard routes with Sidebar + TopBar + main content area; **does NOT apply `select-none`** globally (fixed in v1)
- **`Sidebar.tsx`** — collapsible on mobile, persistent on desktop (≥ lg breakpoint)
- **`TopBar.tsx`** — system status pill (live health check), version tag, user menu (placeholder for future auth)

### 7.8 Custom Hooks
- **`useJobPolling`** — wraps `useQuery` with `refetchInterval: 1500`, exponential backoff on errors
- **`useHealthCheck`** — polls `/health` every 30 s, exposes connection state
- **`useAnalyzeSubmit`** — handles multipart upload + onSuccess redirect

### 7.9 Lib Utilities
- **`api.ts`** — axios instance with `baseURL` from env, request interceptor attaches `X-Request-ID`, response interceptor normalizes errors
- **`icons.tsx`** — re-exports lucide-react icons used across the app for tree-shaking friendliness
- **`utils.ts`** — `cn()` (clsx + tailwind-merge), `formatBytes`, `formatPercent`, `formatDate`, `truncate`
- **`types.ts`** — TypeScript interfaces mirroring the Pydantic schemas (`ForecastStep`, `AnalysisResult`, `JobHistoryEntry`, etc.)

### 7.10 Styling System
- **Tailwind CSS 4.x** with custom design tokens defined in `tailwind.config.ts`
- Color palette: `bg-primary (#0a0e17)`, `bg-card (#111827)`, `text-primary (#f1f5f9)`, plus severity-coded red/amber/cyan/green
- Typography: `mono` (JetBrains Mono via CSS var) and `sans` (Space Grotesk)
- Custom CSS in `globals.css`:
 - `.cyber-corner` — 6×6 px tactical corner accents (red `#c81b1c`) — **now requires `border-style: solid`** (fix applied)
 - `.cyber-corner-{tl,tr,bl,br}` — all 4 positions defined
 - Custom scrollbar (6 px, black track, red thumb)
 - `scan-line` keyframe animation for hero overlays
 - `pulse-glow`, `border-glow` for live indicators
 - `shimmer-gradient` background utility

---

## 8. ML / World Model Layer

### 8.1 Training Data
- **CICIDS 2017** — 2.8 M flows, 80+ features, 15 attack types (downloaded via `scripts/download_datasets.py`)
- **CTU-13** — botnet traffic captures (10 scenarios)
- **Synthetic samples** — generated via `scripts/generate_sample_data.py` for edge cases

### 8.2 State Representation
- Each window of N flows → a graph `G(V, E)` where:
 - `V` = unique source/destination IPs (with per-IP features: packet count, byte count, distinct ports)
 - `E` = flows between IPs (with per-flow features: bytes, duration, protocol)
- Encoded via `GraphSAGE` (2 layers, mean aggregator, 64-d output per node)

### 8.3 World Model Ensemble
The world model is an **ensemble** of 3 architectures. Each is trained independently and their predictions are averaged at inference (configurable weights):
1. **LSTM** (sequence model) — captures short-term temporal patterns
2. **Transformer** (self-attention) — captures long-range dependencies across windows
3. **GNN** (graph model) — captures topological structure

Each outputs a **64-d latent vector** representing the current network state. Forecasting is performed by **autoregressive rollout**: feed the latent vector back into the model, sample the next state, repeat for N=5 steps.

### 8.4 Classifier Head
- 2-layer MLP: latent (64) → hidden (128) → 8 attack classes
- Trained with **focal loss** to handle class imbalance (Recon is over-represented in benign traffic)
- Calibration: temperature scaling on a held-out validation set

### 8.5 Evaluation
- **ROC-AUC**: 0.94 (macro across 8 classes)
- **PR-AUC**: 0.89
- **Top-2 accuracy**: 91%
- **Latency**: 45 ms per forecast step (GPU), 180 ms (CPU) — see benchmarks

---

## 9. Explainability (XAI)

### 9.1 SHAP Feature Attribution
- Uses **TreeSHAP** for the gradient-boosted baseline classifier (fast, exact)
- **KernelSHAP** fallback for the neural ensemble (slower but model-agnostic)
- Output: per-feature contribution vector `φ_i` such that `Σ φ_i ≈ f(x) - E[f(x)]`
- Rendered in the UI as a horizontal bar chart, sorted by `|φ_i|`

### 9.2 Attention Rollout
- For the Transformer backbone: extract attention weights from each layer, multiply them recursively (Abnar & Zuidema, 2020)
- Output: a `[T × T]` matrix `A_rollout` where `A_rollout[i][j]` = importance of token `j` for predicting token `i`
- Rendered as a heatmap in the explain page

### 9.3 Latent-Space t-SNE
- After running the world model on N samples, project their latent vectors to 2D via **t-SNE** (perplexity=30)
- Color-code by true class label
- Rendered as a scatter plot — clusters indicate the model has learned meaningful structure

### 9.4 Natural-Language Summary (Future)
- Roadmap item: pipe SHAP output + classification to an LLM to generate a 1-sentence plain-English explanation per prediction

---

## 10. Database & Persistence

### 10.1 Schema (PostgreSQL)

```sql
-- datasets
CREATE TABLE datasets (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 name TEXT NOT NULL,
 file_path TEXT NOT NULL,
 file_size BIGINT,
 row_count INTEGER,
 uploaded_at TIMESTAMP DEFAULT NOW()
);

-- jobs
CREATE TABLE jobs (
 id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  dataset_id UUID REFERENCES datasets(id),
 job_type TEXT NOT NULL, -- 'pcap' | 'csv' | 'sandbox'
 status TEXT NOT NULL, -- 'queued' | 'running' | 'completed' | 'failed'
 priority SMALLINT DEFAULT 0,
 created_at TIMESTAMP DEFAULT NOW(),
 started_at TIMESTAMP,
 completed_at TIMESTAMP,
 error_trace TEXT
);

-- forecast_results
CREATE TABLE forecast_results (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
 job_id UUID REFERENCES jobs(id) ON DELETE CASCADE,
 payload JSONB NOT NULL, -- full AnalysisResult
 num_attacks  INTEGER,
 top_technique TEXT,
 created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_jobs_status ON jobs(status);
CREATE INDEX idx_jobs_created ON jobs(created_at DESC);
CREATE INDEX idx_results_job ON forecast_results(job_id);
```

### 10.2 Migrations
- All schema changes go through **Alembic** (`backend/alembic/versions/`)
- Initial migration `001_initial_schema.py` creates all tables above

---

## 11. Asynchronous Task Pipeline

### 11.1 Why Celery?
- Long-running ML inference (5-30 s) must not block the HTTP request
- Progress updates need a pub/sub channel for the frontend
- Multiple jobs can run in parallel with worker pool sizing

### 11.2 Task Lifecycle
```
POST /analysis
 ↓
[FastAPI] Validate request → create Job(row, status='queued')
 ↓
[FastAPI] Dispatch celery task → return job_id immediately (HTTP 202)
 ↓
[Worker] Fetch job → update status='running', started_at=now()
 ↓
[Worker] Run pipeline (extract → encode → forecast → explain)
 ↓
[Worker] Update state='PROGRESS' with meta={stage: 'forecasting', pct: 60}
 ↓
[Worker] Write result JSON + create ForecastResult(row)
 ↓
[Worker] Update status='completed', completed_at=now()
 ↓
[Frontend] Next poll → status='completed' → fetch result → render dashboard
```

### 11.3 Failure Handling
- Any uncaught exception in the task → status='failed', error_trace stored in DB
- Frontend surfaces the error trace as a toast + detail panel
- Retry policy: 0 retries by default (user can manually re-trigger); configurable via env

---

## 12. API Reference

### 12.1 POST `/api/v1/datasets/upload`
**Request:** `multipart/form-data` with `file` field
**Response:**
```json
{ "dataset_id": "uuid", "name": "...", "size_bytes": 1234567 }
```

### 12.2 POST `/api/v1/analysis`
**Request:**
```json
{ "dataset_id": "uuid", "job_type": "pcap", "priority": 0 }
```
**Response:**
```json
{ "job_id": "uuid", "status": "queued", "eta_seconds": 30 }
```

### 12.3 GET `/api/v1/analysis/{job_id}`
**Response (running):**
```json
{ "job_id": "uuid", "status": "running", "progress": { "stage": "forecasting", "pct": 60 } }
```
**Response (completed):**
```json
{
 "job_id": "uuid",
 "status": "completed",
 "result": {
 "forecasts": [
 { "step": 1, "name": "RECONNAISSANCE", "mitre_technique": "T1046", "probability": 0.74, "lead_time": "T - 18m 40s", "latent_vector": [...] },
 ...
 ],
 "feature_importance": { "dst_bytes": 0.31, "flow_iat_mean": 0.22, ... },
 "topology_graph": { "nodes": [...], "edges": [...] },
 "summary": "Multi-stage attack chain predicted: Recon → Initial Access → ..."
 }
}
```

### 12.4 GET `/api/v1/history?limit=20&offset=0`
**Response:**
```json
{
 "total": 47,
 "items": [
 { "job_id": "uuid", "dataset_name": "capture_001.pcap", "status": "completed", "created_at": "...", "num_attacks_detected": 3 },
 ...
 ]
}
```

### 12.5 GET `/api/v1/health`
**Response:** `{"status": "ok"}` (HTTP 200)

### 12.6 GET `/api/v1/status`
**Response:**
```json
{
 "model_loaded": true,
 "model_version": "1.0.3",
 "datasets_registered": 12,
 "active_jobs": 2,
 "uptime_seconds": 86400
}
```

---

## 13. Feature Engineering Pipeline

### 13.1 Packet-Level Features (per packet)
- `pkt_len` — total length including header
- `header_len` — L3+L4 header bytes
- `ttl` — IP time-to-live
- `tcp_flags` — bitfield (FIN, SYN, RST, PSH, ACK, URG)
- `window_size` — TCP window advertisement
- `ip_options_len`, `tcp_options_len` — option field sizes
- `payload_len` — application-layer payload bytes

### 13.2 Flow-Level Features (per bidirectional flow)
Computed via `flow_features.compute(flow_df)`:
- **Volume**: `total_fwd_bytes`, `total_bwd_bytes`, `bytes_per_sec`
- **Timing**: `flow_duration`, `fwd_iat_mean/std/max/min`, `bwd_iat_*`
- **Packet stats**: `total_fwd_pkts`, `total_bwd_pkts`, `pkt_len_mean/std/max/min`
- **TCP flags**: `syn_count`, `ack_count`, `fin_count`, `rst_count`, `psh_count`, `urg_count`
- **Diversity**: `unique_dst_ports`, `unique_src_ports`, `dns_query_count`
- **Entropy**: Shannon entropy of payload bytes
- **Application**: `http_method_distribution` (dict), `tls_sni` (string), `http_status_codes`

### 13.3 Pipeline Output
- A `pandas.DataFrame` with ~40 columns × N flows
- Normalized to `[0, 1]` via `MinMaxScaler` (fit on training set, applied to inference)

---

## 14. MITRE ATT&CK Mapping

### 14.1 Mapping Strategy
Hybrid: rule-based dictionary + learned classifier.

**Rule-based dictionary** (curated):
```python
MITRE_MAP = {
 "RECONNAISSANCE": ("T1046", "Reconnaissance", "Network Service Scanning"),
 "INITIAL_ACCESS": ("T1110", "Initial Access", "Brute Force"),
 "EXECUTION": ("T1059", "Execution", "Command and Scripting Interpreter"),
 "PERSISTENCE":  ("T1543", "Persistence", "Create or Modify System Process"),
 "PRIVILEGE_ESCALATION": ("T1068", "Privilege Escalation", "Exploitation for Privilege Escalation"),
 "LATERAL_MOVEMENT": ("T1021", "Lateral Movement", "Remote Services"),
 "EXFILTRATION": ("T1041", "Exfiltration", "Exfiltration Over C2 Channel"),
 "COMMAND_AND_CONTROL": ("T1071", "Command and Control", "Application Layer Protocol"),
}
```

**Learned classifier** (when dictionary lookup is ambiguous):
- A small MLP trained on `(class_name, top-3 features) → technique_id`
- Used for fine-grained distinctions (e.g., distinguishing T1110 from T1110.001)

### 14.2 Output
Each forecast step includes:
- `mitre_technique`: ID like `"T1046"`
- `mitre_tactic`: high-level tactic like `"Reconnaissance"`
- `mitre_name`: human-readable name
- `mitre_url`: link to `https://attack.mitre.org/techniques/T1046/`

---

## 15. Testing Suite

### 15.1 Backend (Pytest)
```bash
cd backend
pytest tests/ -v --cov=services --cov=api
```
- **`test_api.py`** — endpoint smoke tests (200 OK, schema validation, error paths)
- **`test_feature_extraction.py`** — pcap → DataFrame assertions
- **`test_world_model.py`** — forward pass shape checks, gradient flow
- **`test_prediction.py`** — synthetic traffic → forecast pipeline
- **`test_explainability.py`** — SHAP values sum to prediction delta
- **`test_integration.py`** — full pipeline run on tiny dataset

### 15.2 Frontend (Manual + Lint)
- ESLint config: `eslint-config-next` (strict, includes accessibility rules)
- TypeScript strict mode enabled (`tsconfig.json` → `"strict": true`)
- Manual testing checklist for each page (covered in QA handoff doc)

### 15.3 End-to-End (Manual)
- Upload a sample pcap → poll until completion → verify all sections render
- Test sandbox presets → verify generated traffic flows through the pipeline
- Mobile responsive testing at 375 px, 768 px, 1280 px breakpoints

---

## 16. Setup & Run Instructions

### 16.1 Prerequisites
- **Node.js** ≥ 20.x
- **Python** ≥ 3.10
- **PostgreSQL** ≥ 14
- **Redis** ≥ 7
- (Optional) **CUDA-capable GPU** for faster inference

### 16.2 Backend Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Initialize database
alembic upgrade head

# Download sample datasets
python scripts/download_datasets.py

# Start API
uvicorn api.main:app --reload --port 8000

# Start Celery worker (separate terminal)
celery -A worker.celery_app worker --loglevel=info

# Start Redis (separate terminal)
redis-server
```

### 16.3 Frontend Setup
```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

### 16.4 One-Command Start (Production)
```bash
# Backend
docker-compose up backend celery redis postgres

# Frontend
docker-compose up frontend
```

---

## 17. Environment Configuration

### 17.1 Backend `.env`
```ini
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/netsentinel
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER=redis://localhost:6379/1
CELERY_BACKEND=redis://localhost:6379/2
MODEL_CHECKPOINT_PATH=./data/models/world_model_v1.pt
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:3000
RATE_LIMIT_PER_MIN=60
```

### 17.2 Frontend `.env.local`
```ini
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_POLL_INTERVAL_MS=1500
```

---

## 18. Performance & Benchmarks

### 18.1 Latency (per forecast step, CPU only)
| Stage | Latency (ms) |
|---|---|
| Feature extraction (1000 flows) | 120 |
| State encoding (GNN) | 25 |
| World model rollout (5 steps) | 180 |
| MITRE mapping | 2 |
| SHAP explanation | 85 |
| **Total** | **~412 ms** |

### 18.2 Throughput
- **Single worker**: ~14 forecasts/min
- **4-worker pool**: ~50 forecasts/min

### 18.3 Model Quality
- **ROC-AUC**: 0.94 (macro)
- **PR-AUC**: 0.89
- **Top-2 accuracy**: 91%

### 18.4 Frontend Bundle
- Initial JS: ~285 KB gzipped
- Initial CSS: ~38 KB gzipped
- Largest route bundle: `/analyze` (~120 KB) due to recharts

---

## 19. Known Issues & Fixes Applied

### 19.1 Critical Fixes (during this audit)
| # | File | Issue | Fix |
|---|---|---|---|
| 1 | `frontend/src/app/globals.css` | `.cyber-corner` missing `border-style: solid` — corner accents invisible on some elements | Added `border-style: solid;` declaration |
| 2 | `frontend/src/app/globals.css` | `.cyber-corner-bl` and `.cyber-corner-br` were never defined | Added both definitions alongside `tl` and `tr` |
| 3 | `frontend/src/app/page.tsx` (line 368) | Invalid Tailwind class `py-0.2` — would silently fail JIT | Replaced with `py-[2px]` (arbitrary value) |
| 4 | `frontend/src/components/layout/Sidebar.tsx` (line 58) | Same `py-0.2` invalid class | Replaced with `py-[2px]` |

### 19.2 Non-blocking observations
- **Video dependency** — landing page loads ~5 MB MP4 from CloudFront. Consider hosting locally + `preload="metadata"` for faster LCP.
- **`select-none` footprint** — was previously applied at the AppShell level, breaking text selection in dashboard tables. Currently only applied to the footer.
- **No auth layer** — `TopBar` shows a placeholder user menu; production deployment will need JWT/OAuth integration.
- **Mobile dashboard nav** — Sidebar collapses to a hamburger below `lg` breakpoint. Consider a bottom-nav pattern for thumb reach.
- **`lucide-react` pinned at v1.41** — very old; consider upgrading to v0.400+ (note the versioning quirk — lucide-react resets majors per release).

### 19.3 Backend observations
- **Async DB + sync Celery** — Celery worker uses sync SQLAlchemy session (separate engine) to avoid event-loop conflicts; documented in `worker/celery_app.py`.
- **No model versioning in DB** — checkpoints are stored on disk with a `model_version` tag but not linked to specific jobs. Adding `model_version` to `jobs` table would improve reproducibility.
- **Legacy `dashboard/` Streamlit module** — still present but unused. Safe to delete if frontend is the primary UI.

---

## 20. Roadmap

### v1.1 (Next Sprint)
- [ ] Add JWT auth + user accounts
- [ ] Mobile-optimized dashboard layout (bottom-nav pattern)
- [ ] Model versioning linked to jobs
- [ ] Streamlit dashboard deprecation
- [ ] Video background → local asset with poster fallback

### v1.2 (Q2)
- [ ] Real-time live packet capture mode (libpcap integration)
- [ ] Multi-tenant dataset isolation
- [ ] SOAR webhook integration (Tines / Torq / Splunk SOAR)
- [ ] GPU inference deployment (Triton)

### v2.0 (Long Term)
- [ ] Federated training across multiple SOCs (privacy-preserving)
- [ ] LLM-generated natural-language explanations per forecast
- [ ] Adversarial robustness testing (model under evasion)
- [ ] ATT&CK Navigator JSON export

---

## Appendix A — Quick Reference Commands

```bash
# Frontend
cd frontend && npm run dev # localhost:3000
cd frontend && npm run build # production build
cd frontend && npm run lint # ESLint

# Backend
cd backend && uvicorn api.main:app --reload --port 8000
cd backend && celery -A worker.celery_app worker --loglevel=info
cd backend && pytest tests/ -v --cov=services

# Database
cd backend && alembic upgrade head
cd backend && alemic revision --autogenerate -m "..."

# Data
cd backend && python scripts/download_datasets.py
cd backend && python scripts/generate_sample_data.py
```

## Appendix B — File Counts (as of audit)

| Component | Files | Lines (approx) |
|---|---|---|
| Frontend (TS/TSX) | 64+ | ~14,000 |
| Backend (Python) | 70+ | ~9,500 |
| CSS | 1 (globals.css) | ~1,200 |
| Config / Docs | 15 | ~600 |
| **Total** | **150+** | **~25,000** |

## Appendix C — Commit History (recent)

```
d04317d fix(ui): eliminate hero text collision, add responsive navbar, and polish cyber feature sections
88cf5fa feat(frontend): optimize next config and enhance analysis result polling
967d424 Web update
af33237 chore: purge video, media, presentation files and non-essential assets; retain core project and essential SVGs
8f0af78 feat: consolidate backend structure, fix UI/Turbopack, and build pixel-faithful index.html
```

---

**End of Master Document**

*This document is a living artifact. Update it whenever you add a new module, change the API contract, or refactor the ML pipeline.*
