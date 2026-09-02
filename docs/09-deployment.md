# Deployment Guide

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. Prerequisites

- Docker 24+ and Docker Compose 2.20+
- NVIDIA GPU with CUDA 12+ (optional, for faster training)
- 8GB+ RAM
- 20GB+ disk space

---

## 2. Quick Start

```bash
# Clone repository
git clone https://github.com/<username>/netsentinel-ai.git
cd netsentinel-ai

# Copy environment template
cp .env.example .env
# Edit .env with your configuration

# Start all services
docker compose up --build

# Services will be available at:
# - Dashboard: http://localhost:8501
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

---

## 3. Training the Model

```bash
# Download datasets
python scripts/download_datasets.py

# Preprocess data
python scripts/preprocess.py --dataset CIC-IDS2018

# Train world model
python training/train.py --config configs/lstm_config.yaml

# Evaluate
python training/evaluate.py --model models/lstm_dynamics.pt
```

---

## 4. Environment Variables

```env
# Database
DATABASE_URL=postgresql://netsentinel:password@db:5432/netsentinel

# Redis
REDIS_URL=redis://redis:6379/0

# Model paths
MODEL_PATH=/app/models/lstm_dynamics.pt
SCALER_PATH=/app/models/scaler.pkl

# Upload limits
MAX_UPLOAD_SIZE_MB=500
MAX_CONCURRENT_JOBS=3

# Inference
TIME_WINDOW_SECONDS=60
PREDICTION_HORIZON=5
INFILTRATION_THRESHOLD=0.7
```

---

## 5. Docker Compose

```yaml
version: '3.8'
services:
 api:
 build: ./api
 ports:
 - "8000:8000"
 volumes:
 - ./uploads:/app/uploads
 - ./models:/app/models
 environment:
 - DATABASE_URL=postgresql://user:pass@db:5432/netsentinel
 - REDIS_URL=redis://redis:6379/0
 depends_on:
 - db
 - redis

 worker:
 build: ./worker
 volumes:
 - ./uploads:/app/uploads
 depends_on:
 - redis
 - db

 dashboard:
 build: ./dashboard
 ports:
 - "8501:8501"

 db:
 image: timescale/timescaledb:latest-pg15
 environment:
 - POSTGRES_USER=user
 - POSTGRES_PASSWORD=pass
 - POSTGRES_DB=netsentinel
 volumes:
 - ./db/init.sql:/docker-entrypoint-initdb.d/init.sql

 redis:
 image: redis:7-alpine
 ports:
 - "6379:6379"
```

---

## 6. Production Considerations

- Use Nginx reverse proxy for API
- Enable HTTPS with Let's Encrypt
- Set up monitoring (Prometheus + Grafana)
- Configure log rotation
- Regular model retraining pipeline
- Backup strategy for TimescaleDB
