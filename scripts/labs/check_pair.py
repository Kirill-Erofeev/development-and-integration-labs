"""Probe a disposable, isolated pair of running course services."""

import os
from pathlib import Path
import sys
from uuid import UUID

import httpx

from .check_10 import PAYLOAD


def main():
    step, key = sys.argv[1:]
    key = str(UUID(key))
    api = os.getenv("CHECK_API", "http://127.0.0.1:8000")
    notify = os.getenv("NOTIFICATION_URL", "http://127.0.0.1:8001")
    messages = Path(os.environ["CHECK_STORAGE"]) / "messages"
    text = "Прогноз Iris — setosa."
    with httpx.Client(timeout=5, trust_env=False) as client:
        if step in {"create", "repeat", "conflict"}:
            body = {"message_id": key, "text": text if step != "conflict" else "Другой текст"}
            print("POST", notify + "/notifications", body)
            response = client.post(notify + "/notifications", json=body)
            print("HTTP", response.status_code, response.json())
            assert response.status_code == {"create": 201, "repeat": 200, "conflict": 409}[step]
            if step != "conflict":
                expected = "created" if step == "create" else "duplicate"
                assert response.json()["status"] == expected
                assert response.json()["filename"] == key + ".txt"
            assert (messages / (key + ".txt")).read_text(encoding="utf-8") == text
            assert len(list(messages.glob("*.txt"))) == 1
        else:
            assert step in {"predict", "offline"}
            before = set(messages.glob("*.txt"))
            response = client.post(api + "/predict", json=PAYLOAD, headers={"X-Request-ID": key})
            print("POST", response.url, "X-Request-ID:", key)
            print("HTTP", response.status_code, response.json())
            assert response.headers["X-Request-ID"] == key
            created = set(messages.glob("*.txt")) - before
            if step == "offline":
                assert response.status_code == 503 and not created
                print("Новых файлов нет")
            else:
                assert response.status_code == 200 and len(created) == 1
                path = created.pop()
                assert path.read_text(encoding="utf-8") == text
                print("Новый файл сервиса уведомлений:", path.name, text)
        print("var/messages — файлов:", len(list(messages.glob("*.txt"))))
        for path in sorted(messages.glob("*.txt")):
            print(" ", path.name)


if __name__ == "__main__":
    main()
