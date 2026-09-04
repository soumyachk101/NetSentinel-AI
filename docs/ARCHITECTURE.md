# NetSentinel AI — Architecture (2-page brief)

## 1. Pipeline

```text
                +----------------+
                |  INPUT SOURCES |
                | PCAP / CSV /   |
                | live capture*  |
                +-------+--------+
                        |
                        v
                +-------+--------+
                |  EXTRACTION    |
                | flow + packet  |
                | features       |
                +-------+--------+
                        | 32-dim state vector
                        v
                +-------+--------+
                |  WORLD MODEL   |
                | LSTM / Transf. |
                | / GNN dynamics |
                +-------+--------+
                        | K=5-step rollout
                        v
                +-------+--------+
                |    FORECAST    |
                | risk score +   |
                | MITRE 6 stages |
                +-------+--------+
                        |
            +-----------+-----------+
            |                       |
            v                       v
    +-------+-------+       +-------+-------+
    |    EXPLAIN    |       |   DASHBOARD   |
    | SHAP top-K +  |       | Streamlit SOC |
    | attention map |       | 4 pages, 8 viz|
    +---------------+       +---------------+
```

Async path: `POST /api/v1/analyze` → Celery worker → TimescaleDB →
`GET /api/v1/status|results/{session_id}`.

## 2. Tech stack

| Layer | Choice |
|-------|--------|
| API | FastAPI gateway, pydantic v2, `api/routes/` |
| Async | Celery + Redis worker (`worker/`) |
| DB | PostgreSQL + TimescaleDB, Alembic (`db/`, `alembic/`) |
| Models | PyTorch LSTM / Transformer (`models/`), TGAT/GNN (`services/world_model/`) |
| Explain | SHAP + Captum attention |
| Dashboard | Streamlit (`dashboard/app.py`) |
| Deploy | Docker Compose (api, worker, db, redis, dashboard) |
| Quality | black 100, isort black, flake8, mypy --strict, pytest |

## 3. Core contracts

- **32-dim state vector**: flow-level (duration, packet/byte counts, rates,
  IAT stats) + packet-level aggregates + graph context, z-scored via
  `services/world_model/state_representation.py`.
- **K=5 rollout**: dynamics model steps the state forward 5 ticks; each step
  emits a probability and predicted state (`services/prediction/forecaster.py`).
- **MITRE 6 stages**: `normal → reconnaissance → initial_access →
  lateral_movement → command_and_control → exfiltration`
  (`MITREStageClassifier`, 6-way softmax in `models/world_models.py`).
- **Actual API routes**: `POST /api/v1/analyze`,
  `GET /api/v1/status/{session_id}`, `GET /api/v1/results/{session_id}`,
  `GET /api/v1/health`, `GET /api/v1/ready`, `GET /datasets`.
  The wider `/upload, /forecast, /alerts, /shap, /topology` table in the
  README is aspirational SOC-integration surface, not yet implemented.

Full specs: `docs/02-prd.md`, `docs/03-trd.md`, `docs/05-backend.md`.
