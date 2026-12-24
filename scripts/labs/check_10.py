"""Probe the live application and read only this demonstration's generated file."""

import argparse
import os
from pathlib import Path
from uuid import UUID

import httpx

PAYLOAD = {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("step", choices=["predict", "file"])
    args = parser.parse_args()
    base = os.environ.get("CHECK_API", "http://127.0.0.1:8000")
    directory = Path(os.environ.get("NOTIFICATIONS_DIR", "var/notifications"))
    if args.step == "predict":
        with httpx.Client(base_url=base, trust_env=False) as client:
            response = client.get("/health")
            print("GET", response.url, response.status_code, response.json())
            assert response.json()["model_loaded"]
            response = client.post("/predict", json=PAYLOAD)
            print("POST", response.url, PAYLOAD)
            print(response.status_code, response.json())
            assert response.status_code == 200 and response.json()["class_name"] == "setosa"
            files = list(directory.glob("*.txt"))
            assert len(files) == 1
            assert response.headers["X-Request-ID"] in files[0].read_text(encoding="utf-8")
    else:
        files = list(directory.glob("*.txt"))
        assert len(files) == 1
        print(directory, "— файлов:", len(files))
        print(files[0].name)
        body = files[0].read_text(encoding="utf-8")
        assert str(UUID(files[0].stem)) in body and "setosa" in body
        print(body)


if __name__ == "__main__":
    main()
