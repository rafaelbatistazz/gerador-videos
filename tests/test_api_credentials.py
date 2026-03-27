# tests/test_api_credentials.py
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


def test_get_credentials_empty(client):
    resp = client.get("/api/credentials")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)


def test_set_and_get_credential(client):
    resp = client.post("/api/credentials", json={"key": "OPENAI_API_KEY", "value": "sk-test123"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "configured"

    resp2 = client.get("/api/credentials")
    keys = [c["key"] for c in resp2.json()]
    assert "OPENAI_API_KEY" in keys
    # valor nunca retornado
    for c in resp2.json():
        assert "value" not in c or c.get("value") is None


def test_credentials_require_auth():
    from fastapi.testclient import TestClient
    from backend.api.main import create_app
    unauthenticated = TestClient(create_app())
    resp = unauthenticated.get("/api/credentials")
    assert resp.status_code == 401
