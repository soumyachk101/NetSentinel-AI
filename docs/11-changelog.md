# Changelog

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## [Unreleased]

### Added
- Celery worker wiring (`worker/`) for async analyze pipeline
- Baseline comparison harness (`scripts/benchmark.py`, `scripts/benchmark_latency.py`)
- `test_data/` sample-fixture layout + `notebooks/00_eda.py` minimal EDA

## [1.0.0] - 2026-09-02

### Added
- Initial project structure
- Feature extraction pipeline (flow + packet level)
- LSTM-based world model
- Transformer-based world model (`TransformerDynamicsModel`)
- Graph Neural Network variant (TGAT/GNN dynamics in `services/world_model/`)
- K-step forward simulation
- MITRE ATT&CK stage mapping
- SHAP explainability integration
- Streamlit dashboard
- FastAPI backend
- Docker Compose deployment
- Complete documentation suite

### Planned
- Real-time live capture support
- Multi-dataset evaluation
- Model ensemble approach
- Advanced visualization (3D network topology)
