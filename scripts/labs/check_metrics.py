"""Gather bounded excerpts and full Prometheus snapshots from disposable services."""

import json
import os
from pathlib import Path
import sys
from uuid import UUID

import httpx

from .check_10 import PAYLOAD


def probe(api, notify, output, action, key):
    headers = {"X-Request-ID": key}
    targets = {"predict": api, "notify": notify}
    if action in {"before", "after", "failure"}:
        snapshots = {}
        for service, base in targets.items():
            r = httpx.get(base + "/metrics", trust_env=False)
            r.raise_for_status()
            snapshots[service] = r.text
            assert key not in r.text and "message_id" not in r.text and "request_id" not in r.text
            path = output / f"{service}-{action}.prom"
            path.write_bytes(r.content)
            print("GET", r.url, r.status_code, path.name)
            for line in r.text.splitlines():
                if line.startswith(("notification_requests_total{", "notification_files_created_total ")):
                    print(line)
                if line.startswith(("api_http_requests_total{", "api_http_request_duration_seconds_count{")):
                    if 'method="POST"' in line:
                        print(line)
        if action == "after":
            assert 'notification_requests_total{outcome="duplicate"} 1.0' in snapshots["notify"]
            assert 'notification_requests_total{outcome="conflict"} 1.0' in snapshots["notify"]
            assert "notification_files_created_total 1.0" in snapshots["notify"]
        if action == "failure":
            assert 'notification_requests_total{outcome="error"} 1.0' in snapshots["notify"]
            assert "notification_files_created_total 0.0" in snapshots["notify"]
            assert all('status_class="5xx"' in text for text in snapshots.values())
    elif action in {"health", "down"}:
        for base in targets.values():
            for endpoint in ("/health", "/ready"):
                r = httpx.get(base + endpoint, trust_env=False, headers=headers)
                print("GET", r.url, r.status_code, r.json())
                assert r.status_code == (503 if endpoint == "/ready" and action == "down" else 200)
    elif action in {"predict", "rejected"}:
        folder = Path(os.environ["CHECK_STORAGE"]) / "messages"
        before = set(folder.glob("*.txt"))
        result = httpx.post(api + "/predict", json=PAYLOAD, headers=headers, trust_env=False)
        print("POST", result.url, "X-Request-ID:", result.headers["X-Request-ID"])
        print(result.status_code, result.json())
        assert result.headers["X-Request-ID"] == key
        new = set(folder.glob("*.txt")) - before
        print("Новых файлов:", len(new))
        if action == "rejected":
            assert result.status_code == 503 and not new
        else:
            assert result.status_code == 200 and len(new) == 1
            print("Файл уведомления:", new.pop().name)
    elif action == "repeat":
        folder = Path(os.environ["CHECK_STORAGE"]) / "messages"
        path, = folder.glob("*.txt")
        original = path.read_text(encoding="utf-8")
        for text, code in [(original, 200), (original + "!", 409)]:
            r = httpx.post(notify + "/notifications", json={"message_id": path.stem, "text": text},
                           trust_env=False)
            print("POST", r.url, r.status_code, r.json())
            assert r.status_code == code and list(folder.glob("*.txt")) == [path]
            assert path.read_text(encoding="utf-8") == original
            print("Файлов: 1, исходное сообщение сохранено")
    else:
        for source in ("predict", "normal" if action == "trace" else "unavailable"):
            lines = (output / f"{source}.log").read_text(encoding="utf-8").splitlines()
            events = [json.loads(line) for line in lines if line.startswith("{") and key in line]
            assert events
            if action == "error":
                assert any(e["level"] == "ERROR" for e in events)
            for event in events:
                print(json.dumps(event, ensure_ascii=False))


if __name__ == "__main__":
    step, identifier = sys.argv[1:]
    probe(os.environ["CHECK_API"], os.environ["NOTIFICATION_URL"],
          Path(os.environ["CHECK_LOGS"]), step, str(UUID(identifier)))
