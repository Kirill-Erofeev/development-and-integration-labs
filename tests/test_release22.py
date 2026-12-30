import json
from uuid import UUID, uuid4

import httpx
from fastapi.testclient import TestClient

from app.api import create_app


def test_reused_trace_keeps_predictions_distinct(monkeypatch, synthetic_model_path, payload):
    sent = []

    def acknowledge(request):
        sent.append(request)
        key = json.loads(request.content)["message_id"]
        return httpx.Response(201, json={
            "message_id": key, "filename": f"{key}.txt", "status": "created",
        })

    monkeypatch.setenv("NOTIFICATION_MODE", "http")
    monkeypatch.setenv("NOTIFICATION_URL", "http://notify.test")
    # Keep the real client and HTTP serialization, intercepting only the transport.
    transport = httpx.MockTransport(acknowledge)
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", transport.handle_request)

    trace = str(uuid4())
    headers = {"X-Request-ID": trace}
    with TestClient(create_app(synthetic_model_path)) as client:
        def predict(width):
            count = len(sent)
            response = client.post("/predict", headers=headers, json={**payload, "petal_width": width})
            assert response.status_code == 200
            assert response.headers["X-Request-ID"] == trace
            assert response.json() == {"request_id": trace, "class_id": 2, "class_name": "gamma"}
            key = response.headers["X-Message-ID"]
            assert UUID(key).version == 4 and key != trace
            assert len(sent) == count + 1
            request = sent[-1]
            assert request.method == "POST" and str(request.url) == "http://notify.test/notifications"
            assert request.headers["X-Request-ID"] == trace
            assert json.loads(request.content) == {"message_id": key, "text": "Прогноз Iris — gamma."}
            return key

        first = predict(0.2)
        invalid = client.post("/predict", headers=headers, json={**payload, "petal_width": 0.0})
        assert invalid.status_code == 422
        assert invalid.headers["X-Request-ID"] == invalid.json()["request_id"] == trace
        assert invalid.json()["detail"][0]["loc"] == ["body", "petal_width"]
        assert "X-Message-ID" not in invalid.headers and "notification" not in invalid.json()
        assert len(sent) == 1
        assert predict(0.4) != first
