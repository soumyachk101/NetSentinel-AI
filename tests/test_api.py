"""API endpoint tests for NetSentinel AI.

Routers expose relative paths (e.g. "/analyze", "/health") and are
mounted under "/api/v1" — same as api/main.py (senior convention:
prefix once in main, not in decorators).

All tests are hermetic: the DB manager is faked via monkeypatch (no
Postgres/Redis needed) and the Celery task is stubbed through
``sys.modules`` so no broker connection is attempted.
"""

import sys
import types
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.routes import analysis, datasets, health


def _build_test_app() -> FastAPI:
    app = FastAPI(title="NetSentinel AI Test")
    app.include_router(analysis.router, prefix="/api/v1")
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(datasets.router, prefix="/api/v1")
    return app


@pytest.fixture()
def client():
    return TestClient(_build_test_app())


def _fake_db_manager(session_record=None):
    """Fake DatabaseManager exposing get_session() + health_check()."""
    manager = MagicMock()
    session = MagicMock()
    query = MagicMock()
    query.filter.return_value = query
    query.order_by.return_value = query
    query.first.return_value = session_record
    query.all.return_value = []
    session.query.return_value = query

    @contextmanager
    def _get_session():
        yield session

    manager.get_session = _get_session
    manager.health_check.return_value = {
        "status": "healthy",
        "database": "connected",
    }
    return manager


@pytest.fixture()
def fake_db(monkeypatch):
    """Route both DB accessors at stub managers (default: no rows)."""
    manager = _fake_db_manager()
    monkeypatch.setattr(analysis, "get_db_manager", lambda: manager)
    monkeypatch.setattr(health, "_get_db_manager", lambda: manager)
    return manager


@pytest.fixture()
def stub_celery(monkeypatch, tmp_path):
    """Stub worker.tasks.analysis_tasks and redirect uploads into tmp_path."""
    worker_pkg = types.ModuleType("worker")
    worker_pkg.__path__ = []
    tasks_pkg = types.ModuleType("worker.tasks")
    tasks_pkg.__path__ = []
    tasks_mod = types.ModuleType("worker.tasks.analysis_tasks")
    tasks_mod.analyze_traffic_task = MagicMock()
    monkeypatch.setitem(sys.modules, "worker", worker_pkg)
    monkeypatch.setitem(sys.modules, "worker.tasks", tasks_pkg)
    monkeypatch.setitem(sys.modules, "worker.tasks.analysis_tasks", tasks_mod)
    monkeypatch.setattr(analysis, "UPLOAD_DIR", str(tmp_path))
    return tasks_mod


def test_health_check(client, fake_db):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data


def test_ready(client, fake_db):
    response = client.get("/api/v1/ready")
    assert response.status_code in [200, 503]


def test_analyze_invalid_file(client, fake_db, stub_celery):
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("test.txt", b"not a pcap", "text/plain")},
    )
    assert response.status_code == 400


def test_status_not_found(client, fake_db):
    response = client.get("/api/v1/status/nonexistent")
    assert response.status_code == 404


def test_analyze_valid_csv(client, fake_db, stub_celery, temp_csv_file):
    """A valid CSV upload is accepted with 202 + session_id."""
    with open(temp_csv_file, "rb") as fh:
        content = fh.read()
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("flows.csv", content, "text/csv")},
    )
    assert response.status_code == 202
    data = response.json()
    assert "session_id" in data
    assert data["status"] == "processing"
    stub_celery.analyze_traffic_task.delay.assert_called_once()


def test_results_not_found(client, fake_db):
    """Unknown session ids return 404 on the results endpoint."""
    response = client.get("/api/v1/results/nonexistent")
    assert response.status_code == 404


def test_results_still_processing(client, monkeypatch):
    """A session stuck in processing returns 425 Too Early."""
    record = SimpleNamespace(status="processing")
    manager = _fake_db_manager(session_record=record)
    monkeypatch.setattr(analysis, "get_db_manager", lambda: manager)
    response = client.get("/api/v1/results/some-session-id")
    assert response.status_code == 425
