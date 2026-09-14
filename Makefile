# =============================================================================
# NetSentinel AI — Development Makefile
# =============================================================================

.PHONY: help install install-dev dev test test-api test-unit test-integration \
 lint format typecheck clean docker-build docker-up docker-down docker-logs \
 docker-restart db-shell db-migrate db-reset worker worker-logs \
 benchmark benchmark-latency run-api run-worker pre-commit

help:
 @echo "=========================================="
 @echo " NetSentinel AI — Available Commands"
 @echo "=========================================="
 @echo ""
 @echo " Setup:"
 @echo " make install — Install production dependencies"
 @echo " make install-dev — Install all dependencies (including dev)"
 @echo ""
 @echo " Development:"
 @echo " make dev — Run Streamlit dashboard locally"
 @echo " make run-api — Run FastAPI server locally with reload"
 @echo " make run-worker — Run Celery worker locally"
 @echo ""
 @echo " Testing:"
 @echo " make test — Run full test suite with coverage"
 @echo " make test-api — Run API tests only"
 @echo " make test-unit — Run unit tests only"
 @echo " make test-integration — Run integration tests only"
 @echo ""
 @echo " Code Quality:"
 @echo " make lint — Run flake8 linter"
 @echo " make format — Format code with black"
 @echo " make typecheck — Run mypy type checker"
 @echo " make pre-commit — Run all pre-commit checks"
 @echo ""
 @echo " Docker:"
 @echo " make docker-build — Build all Docker images"
 @echo " make docker-up — Start all services (detached)"
 @echo " make docker-down — Stop all services"
 @echo " make docker-restart — Restart all services"
 @echo " make docker-logs — Follow logs from all services"
 @echo " make worker-logs — Follow Celery worker logs"
 @echo ""
 @echo " Database:"
 @echo " make db-shell — Open PostgreSQL shell"
 @echo " make db-migrate — Run Alembic migrations"
 @echo " make db-reset — Reset database (WARNING: drops all data)"
 @echo ""
 @echo " Benchmarking:"
 @echo " make benchmark — Run model benchmark (world model vs baseline)"
 @echo " make benchmark-latency — Run inference latency benchmark"
 @echo ""
 @echo " Maintenance:"
 @echo " make clean — Remove generated files and caches"
 @echo ""

# ---- Setup ----
install:
	pip install -r backend/requirements.txt

install-dev: install
	pip install -r backend/requirements-dev.txt
	pip install -r backend/requirements-dashboard.txt

# ---- Development Servers ----
dev:
	cd backend && streamlit run dashboard/app.py --server.port 8501 --server.address 0.0.0.0

run-api:
	cd backend && uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload --log-level debug

run-worker:
	cd backend && celery -A worker.celery_app worker --loglevel=debug --concurrency=1

# ---- Testing ----
test:
	cd backend && pytest tests/ -v --cov=services --cov=api --cov=training --cov-report=term-missing --cov-report=html

test-api:
	cd backend && pytest tests/test_api.py -v

test-unit:
	cd backend && pytest tests/ -v -k "not integration"

test-integration:
	cd backend && pytest tests/test_integration.py -v

# ---- Code Quality ----
lint:
	cd backend && flake8 services/ api/ training/ scripts/ --max-line-length=100 --extend-ignore=E501,W503

format:
	cd backend && black services/ api/ training/ scripts/ tests/ --line-length=100
	cd backend && isort services/ api/ training/ scripts/ tests/

typecheck:
	cd backend && mypy services/ api/ training/ --strict

pre-commit: lint format typecheck test

# ---- Docker ----
docker-build:
 docker compose build

docker-up:
 docker compose up -d

docker-down:
 docker compose down

docker-restart: docker-down docker-up

docker-logs:
 docker compose logs -f --tail=100

worker-logs:
 docker compose logs -f --tail=100 worker

# ---- Database ----
db-shell:
 docker compose exec db psql -U netsentinel -d netsentinel

db-migrate:
 alembic upgrade head

db-reset:
 @echo "WARNING: This will drop all database data!"
 @echo "Press Ctrl+C to cancel, or wait 5 seconds to continue..."
 @sleep 5
 docker compose exec db psql -U netsentinel -c "DROP DATABASE IF EXISTS netsentinel;"
 docker compose exec db psql -U netsentinel -c "CREATE DATABASE netsentinel;"
 docker compose exec db psql -U netsentinel -d netsentinel -f /docker-entrypoint-initdb.d/init.sql

# ---- Benchmarking ----
benchmark:
 python scripts/benchmark.py

benchmark-latency:
 python scripts/benchmark_latency.py

# ---- Maintenance ----
clean:
 find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
 find . -type f -name '*.pyc' -delete 2>/dev/null || true
 find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
 find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
 find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
 rm -f .coverage coverage.xml
 rm -rf uploads/*
 rm -rf logs/*
 @echo "Cleaned."
