from uuid import UUID, uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.notification_client import NotificationClient


def test_http_delivery(synthetic_model_path, payload, monkeypatch):
    trace = str(uuid4())
    calls = []

    def post(url, *, json, headers, timeout, trust_env):
        calls.append(json)
        assert headers["X-Request-ID"] == trace
        assert url == "http://notify:8001/notifications" and timeout == 1.5
        assert UUID(json["message_id"]).version == 4 and "gamma" in json["text"]
        key = json["message_id"]
        return httpx.Response(201, json={"message_id": key, "status": "created", "filename": key + ".txt"})

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    monkeypatch.setenv("NOTIFICATION_URL", "http://notify:8001/")
    monkeypatch.setenv("NOTIFICATION_TIMEOUT", "1.5")
    with TestClient(create_app(synthetic_model_path)) as client:
        assert client.post("/predict", json={}).status_code == 422
        assert client.post("/predict", json=payload, headers={"X-Request-ID": trace}).status_code == 200
    assert len(calls) == 1


@pytest.mark.parametrize("failure,status", [
    (httpx.ConnectError("private"), 503), (httpx.ReadTimeout("private"), 504),
    (httpx.Response(201, json={"status": "created"}), 502),
    (httpx.Response(409), 409), (httpx.Response(503), 503), (httpx.Response(500), 502),
])
def test_delivery_errors(failure, status, synthetic_model_path, payload, monkeypatch):
    def fail(*args, **kwargs):
        if isinstance(failure, Exception):
            raise failure
        return failure

    monkeypatch.setattr(httpx, "post", fail)
    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    with TestClient(create_app(synthetic_model_path)) as client:
        result = client.post("/predict", json=payload)
    assert result.status_code == status
    assert result.headers["X-Request-ID"] == result.json()["request_id"]
    assert "private" not in result.text


@pytest.mark.parametrize("value", ["nan", "0", "inf", "-1"])
def test_invalid_timeout(monkeypatch, value):
    monkeypatch.setenv("NOTIFICATION_TIMEOUT", value)
    with pytest.raises(ValueError):
        NotificationClient.from_env()
