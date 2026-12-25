import json
from uuid import UUID, uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api import create_app
from app.observability import logger


@pytest.mark.parametrize("failure,status,reason", [
    (httpx.ConnectError("synthetic-error"), 503, "notification_unreachable"),
    (httpx.ConnectTimeout("synthetic-error"), 504, "notification_timeout"),
    (httpx.ReadTimeout("synthetic-error"), 504, "notification_timeout"),
    (httpx.Response(503, text="synthetic-error"), 503, "notification_service_unavailable"),
    (httpx.Response(409), 409, "message_conflict"),
    (httpx.Response(201, json={"status": "created"}), 502, "notification_invalid_response"),
])
def test_retain_exact_notification_on_delivery_failure(
    failure, status, reason, monkeypatch, synthetic_model_path, payload,
):
    sent = []
    events = []
    trace = str(uuid4())

    def post(url, *, json, headers, timeout, trust_env):
        sent.append(json.copy())
        assert timeout == 3 and not trust_env
        assert headers["X-Request-ID"] == trace
        if isinstance(failure, Exception):
            raise failure
        return failure

    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    monkeypatch.setenv("NOTIFICATION_TIMEOUT", "3")
    monkeypatch.setenv("NOTIFICATION_URL", "http://synthetic-user:synthetic-value@notify:8001/internal")
    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(logger, "log", lambda level, value: events.append(json.loads(value)))
    with TestClient(create_app(synthetic_model_path)) as client:
        response = client.post("/predict", headers={"X-Request-ID": trace}, json=payload)
    assert response.status_code == status
    assert response.headers["X-Request-ID"] == trace
    key = response.headers["X-Message-ID"]
    assert UUID(key).version == 4 and key != trace
    assert sent == [{"message_id": key, "text": "Прогноз Iris — gamma."}]
    assert response.json() == {"request_id": trace, "detail": reason, "notification": sent[0]}
    error, = [e for e in events if e["event"] == "notify_error"]
    assert error["request_id"] == trace and error["message_id"] == key
    assert error["reason"] == reason and error["status"] == status
    assert error["dependency"] == "http://notify:8001/notifications"
    assert not any(e["event"] == "notify_result" for e in events)
    assert all(part not in response.text + str(events) for part in (
        "synthetic-user", "synthetic-value", "synthetic-error", "/internal",
    ))
    assert all(field not in str(events) for field in ("gamma", "sepal_length", "petal_width"))


def test_unattempted_delivery_has_no_retry_body(client, payload):
    invalid = client.post("/predict", json={})
    client.app.state.model_service = None
    unready = client.post("/predict", json=payload)
    assert (invalid.status_code, unready.status_code) == (422, 503)
    for response in (invalid, unready):
        assert "notification" not in response.json()
        assert "X-Message-ID" not in response.headers


def test_delivery_contract_in_openapi(client):
    schema = client.get("/openapi.json").json()
    responses = schema["paths"]["/predict"]["post"]["responses"]
    for code in ("200", "409", "502", "503", "504"):
        assert responses[code]["headers"]["X-Message-ID"]["schema"]["format"] == "uuid"
    assert "X-Message-ID" not in responses["422"]["headers"]
    models = schema["components"]["schemas"]
    assert "notification" in models["PredictErrorResponse"]["properties"]
    assert set(models["RetryNotification"]["required"]) == {"message_id", "text"}
