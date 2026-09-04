"""API endpoint tests."""

import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data


def test_ready():
    response = client.get("/api/v1/ready")
    assert response.status_code in [200, 503]


def test_analyze_invalid_file():
    response = client.post(
        "/api/v1/analyze",
        files={"file": ("test.txt", b"not a pcap", "text/plain")},
    )
    assert response.status_code == 400


def test_status_not_found():
    response = client.get("/api/v1/status/nonexistent")
    assert response.status_code == 404
