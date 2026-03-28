# tests/test_integration_smoke.py
"""
Smoke test: verifies the full job lifecycle via the API without calling
any external services (OpenAI, ElevenLabs, Kling, Google).
"""
import base64
import json
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest
from fastapi.testclient import TestClient
from backend.models import Base

AUTH_HEADER = {"Authorization": "Basic " + base64.b64encode(b"test:test").decode()}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_USERNAME", "test")
    monkeypatch.setenv("APP_PASSWORD", "test")
    monkeypatch.setenv("APP_SECRET_KEY", "test-secret-key-32-chars-xxxxxxxxx")
    from backend.config import get_settings
    get_settings.cache_clear()
    from backend.database import get_engine
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    from backend.api.main import create_app
    return TestClient(create_app(), headers=AUTH_HEADER)


def test_styles_returns_all_8(client):
    resp = client.get("/api/styles")
    assert resp.status_code == 200
    styles = resp.json()
    assert len(styles) == 8
    ids = {s["id"] for s in styles}
    assert "horror" in ids
    assert "motivacional" in ids
    assert "podcast" in ids


def test_full_job_lifecycle(client):
    # Create
    resp = client.post("/api/jobs", json={"style_id": "horror", "topic": "Fantasma na escola"})
    assert resp.status_code == 200
    job = resp.json()
    job_id = job["id"]
    assert job["status"] == "pending"
    assert job["progress"] == 0

    # Read
    resp = client.get(f"/api/jobs/{job_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == job_id

    # List
    resp = client.get("/api/jobs")
    assert resp.status_code == 200
    assert any(j["id"] == job_id for j in resp.json())

    # Cancel — sets cancel_requested flag (status changes when pipeline runs)
    resp = client.post(f"/api/jobs/{job_id}/cancel")
    assert resp.status_code == 200
    assert "Cancelamento solicitado" in resp.json().get("message", "")


def test_credential_roundtrip(client):
    # Set a credential (backend stores and lists with UPPERCASE keys)
    resp = client.post("/api/credentials", json={"key": "OPENAI_API_KEY", "value": "sk-test"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "configured"

    # Get it back — listed as configured
    resp = client.get("/api/credentials")
    assert resp.status_code == 200
    creds = resp.json()
    openai_cred = next((c for c in creds if c["key"] == "OPENAI_API_KEY"), None)
    assert openai_cred is not None
    assert openai_cred["status"] == "configured"


def test_job_not_found_returns_404(client):
    resp = client.get("/api/jobs/does-not-exist")
    assert resp.status_code == 404


def test_retry_pending_job_returns_400(client):
    # retry is only allowed for failed or cancelled jobs
    resp = client.post("/api/jobs", json={"style_id": "horror", "topic": "Teste retry"})
    job_id = resp.json()["id"]
    resp = client.post(f"/api/jobs/{job_id}/retry")
    assert resp.status_code == 400
