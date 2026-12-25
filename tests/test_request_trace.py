import json
from uuid import UUID, uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.observability import logger
from src.request_id import resolve_request_id


@pytest.mark.parametrize("invalid", [
    "a" * 1024, "a" * 32 + "\r\n", "a" * 32 + "\nInjected", "-" * 50 + "a" * 32,
])
def test_unsafe_request_id_is_replaced(invalid):
    assert UUID(resolve_request_id(invalid)).version == 4


def test_trace_covers_delivery_and_invalid_input(monkeypatch, synthetic_model_path, payload):
    events = []
    calls = []

    def post(url, *, json, headers, **kwargs):
        message_id = json["message_id"]
        calls.append((headers["X-Request-ID"], message_id))
        return httpx.Response(201, json={
            "status": "created", "message_id": message_id, "filename": f"{message_id}.txt",
        })

    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    monkeypatch.setattr(logger, "log", lambda level, value: events.append(json.loads(value)))
    ids = [str(uuid4()), str(uuid4())]
    with TestClient(create_app(synthetic_model_path)) as client:
        for headers in (
            {"X-Request-ID": ids[0]}, {"X-Request-ID": ids[1]}, {},
            [("X-Request-ID", ids[0]), ("X-Request-ID", ids[1])],
        ):
            response = client.post("/predict", headers=headers, json=payload)
            assert response.status_code == 200
            trace = response.headers["X-Request-ID"]
            message = response.headers["X-Message-ID"]
            assert trace == response.json()["request_id"] and trace != message
            assert UUID(message).version == 4 and calls[-1] == (trace, message)
            if headers and isinstance(headers, dict):
                assert trace == headers["X-Request-ID"]
            else:
                assert trace not in ids and UUID(trace).version == 4
            chain = [e for e in events if e["request_id"] == trace]
            assert [e["event"] for e in chain] == [
                "request_started", "notify_call", "notify_result", "request_finished",
            ]
            assert chain[1]["message_id"] == chain[2]["message_id"] == message
            assert chain[2]["outcome"] == "created"
        assert len({key for key, _ in calls}) == len({key for _, key in calls}) == 4
        bad_trace = str(uuid4())
        bad = client.post("/predict", headers={"X-Request-ID": bad_trace},
                          json={**payload, "petal_width": "synthetic-invalid"})
        assert bad.status_code == 422 and len(calls) == 4
        assert bad.headers["X-Request-ID"] == bad.json()["request_id"] == bad_trace
        assert "X-Message-ID" not in bad.headers
        rejected = [e for e in events if e["request_id"] == bad_trace]
        assert [e["event"] for e in rejected] == ["request_started", "request_finished"]
        assert rejected[-1]["reason"] == "invalid_input"
        assert all(e["service"] == "predict" for e in events)
        assert "synthetic-invalid" not in str(events) and "petal_width" not in str(events)


def test_duplicate_confirmation_is_not_logged_as_creation(monkeypatch, synthetic_model_path, payload):
    events = []

    def duplicate(url, *, json, **kwargs):
        key = json["message_id"]
        return httpx.Response(200, json={
            "status": "duplicate", "filename": f"{key}.txt", "message_id": key,
        })

    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    monkeypatch.setattr(httpx, "post", duplicate)
    monkeypatch.setattr(logger, "log", lambda level, value: events.append(json.loads(value)))
    with TestClient(create_app(synthetic_model_path)) as client:
        response = client.post("/predict", json=payload)
    assert response.status_code == 200
    result, = [e for e in events if e["event"] == "notify_result"]
    assert result["message_id"] == response.headers["X-Message-ID"]
    assert result["outcome"] == "duplicate"
