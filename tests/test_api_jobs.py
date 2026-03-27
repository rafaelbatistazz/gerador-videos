# tests/test_api_jobs.py
import base64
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


def test_create_job(client):
    resp = client.post("/api/jobs", json={"style_id": "horror", "topic": "Lobisomem na floresta"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["style_id"] == "horror"
    assert data["status"] == "pending"
    assert "id" in data


def test_get_job(client):
    create = client.post("/api/jobs", json={"style_id": "horror", "topic": "Teste"})
    job_id = create.json()["id"]
    resp = client.get(f"/api/jobs/{job_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == job_id


def test_list_jobs(client):
    client.post("/api/jobs", json={"style_id": "animais", "topic": "Leão"})
    client.post("/api/jobs", json={"style_id": "podcast", "topic": "IA"})
    resp = client.get("/api/jobs")
    assert resp.status_code == 200
    assert len(resp.json()) >= 2


def test_cancel_job(client):
    create = client.post("/api/jobs", json={"style_id": "horror", "topic": "Teste cancel"})
    job_id = create.json()["id"]
    resp = client.post(f"/api/jobs/{job_id}/cancel")
    assert resp.status_code == 200


def test_job_not_found(client):
    resp = client.get("/api/jobs/nonexistent-id")
    assert resp.status_code == 404
