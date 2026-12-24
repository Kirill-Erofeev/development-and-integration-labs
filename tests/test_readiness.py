import json
from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.observability import logger


@pytest.mark.parametrize("status,expected", [(200, 200), (503, 503), (404, 503), (None, 503)])
def test_liveness_and_readiness(status, expected, synthetic_model_path, monkeypatch):
    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    calls = []
    trace = str(uuid4())

    def get(url, *, headers, timeout, trust_env):
        calls.append(url)
        assert url.endswith("/ready") and 0 < timeout <= 1 and headers["X-Request-ID"] == trace
        if not status:
            raise httpx.ConnectTimeout("private")
        return httpx.Response(status, json={"status": "ready", "reason": "private"})

    monkeypatch.setattr(httpx, "get", get)
    with TestClient(create_app(synthetic_model_path)) as client:
        assert client.get("/health").status_code == 200
        assert not calls
        r = client.get("/ready", headers={"X-Request-ID": trace})
        assert len(calls) == 1 and r.status_code == expected and "private" not in r.text
        if expected == 503:
            assert r.json()["reason"] == "notification_service_unavailable"
        client.app.state.model_service = None
        assert client.get("/ready").json()["reason"] == "model_unavailable"
        assert len(calls) == 1


def test_unavailable_preserves_request_identity(synthetic_model_path, payload, monkeypatch):
    events = []
    trace = str(uuid4())
    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    monkeypatch.setattr(logger, "log", lambda level, event: events.append(json.loads(event)))

    def unavailable(url, **kwargs):
        assert kwargs["headers"]["X-Request-ID"] == trace
        return httpx.Response(503, json={"detail": "private"})

    monkeypatch.setattr(httpx, "post", unavailable)
    with TestClient(create_app(synthetic_model_path)) as client:
        result = client.post("/predict", headers={"X-Request-ID": trace}, json=payload)
        assert result.status_code == 503 and result.json()["request_id"] == trace
        assert "private" not in result.text
        assert any(e["request_id"] == trace and e["level"] == "ERROR" and
                   e["error_type"] == "integration" and e["status"] == 503 for e in events)
