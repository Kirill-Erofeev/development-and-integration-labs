import json
from uuid import UUID, uuid4

import httpx
from fastapi.testclient import TestClient
from prometheus_client.parser import text_string_to_metric_families

from app.api import create_app
from app.observability import logger


def test_bounded_metrics_and_trace(synthetic_model_path, payload, monkeypatch):
    key = str(uuid4())
    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    received = []

    def post(*args, **kwargs):
        received.append(kwargs["headers"]["X-Request-ID"])
        message_id = kwargs["json"]["message_id"]
        return httpx.Response(201, json={
            "status": "created", "message_id": message_id, "filename": f"{message_id}.txt",
        })

    events = []
    monkeypatch.setattr(logger, "log", lambda level, value: events.append(json.loads(value)))
    monkeypatch.setattr(httpx, "post", post)
    with TestClient(create_app(synthetic_model_path), client=("127.0.0.1", 41000)) as client:
        before = client.get("/metrics")
        assert before.status_code == 200 and 'route="/predict"' not in before.text
        r = client.post("/predict", json=payload, headers={"X-Request-ID": key})
        assert r.status_code == 200 and r.headers["X-Request-ID"] == key
        bad = client.post("/predict", json={})
        assert bad.status_code == 422 and UUID(bad.headers["X-Request-ID"])
        client.get("/" + key)
        text = client.get("/metrics").text
    assert received == [key]
    assert key not in text and "message_id" not in text and "request_id" not in text
    samples = [s for f in text_string_to_metric_families(text) for s in f.samples
               if s.labels.get("route") == "/predict"]
    assert {s.labels["status_class"]: s.value for s in samples
            if s.name == "api_http_requests_total"} == {"2xx": 1, "4xx": 1}
    assert sum(s.value for s in samples if s.name == "api_http_request_duration_seconds_count") == 2
    assert any(e["request_id"] == key and e.get("status") == 200 for e in events)
    assert any(e.get("error_type") == "user" and e["level"] == "ERROR" for e in events)


def test_metrics_block_external_clients(synthetic_model_path):
    with TestClient(create_app(synthetic_model_path), client=("192.0.2.1", 41234)) as client:
        assert client.get("/metrics", headers={"X-Forwarded-For": "127.0.0.1"}).status_code == 403
