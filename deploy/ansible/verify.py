"""Verify an isolated deployment from a read-only mount of the notification volume."""

import argparse
import json
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import UUID, uuid4


ROOT = Path("/app/var")
HTTP = build_opener(ProxyHandler({}))


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def call(url, payload=None, request_id=None):
    headers = {"Content-Type": "application/json"}
    if request_id is not None:
        headers["X-Request-ID"] = request_id
    data = None if payload is None else json.dumps(payload).encode()
    with HTTP.open(Request(url, data=data, headers=headers), timeout=10) as reply:
        return json.load(reply)


def wait_ready(url):
    for attempt in range(30):
        try:
            call(url + "/ready")
            print(f"GET {url}/ready OK", flush=True)
            return
        except (URLError, TimeoutError):
            if attempt == 29:
                raise
            time.sleep(1)


def files():
    return set((ROOT / "messages").glob("*.txt"))


def check_saved(message_id):
    message = ROOT / "messages" / f"{message_id}.txt"
    require(message.is_file() and message.stat().st_size > 0, f"Missing {message}")
    index = ROOT / "processed_ids.json"
    ids = json.loads(index.read_text(encoding="utf-8"))
    require(message_id in ids, f"{message_id} missing from {index}")
    print(f"Volume contains {message.name} and its ID in {index.name}")


def verify(args):
    predict = f"http://ri-predict-{args.lab}:8000"
    notify = f"http://ri-notify-{args.lab}:8001"
    wait_ready(predict)
    wait_ready(notify)
    message_id = str(args.message_id or uuid4())
    print(f"message_id={message_id}", flush=True)
    payload = {"message_id": message_id, "text": f"Ansible {args.lab} persistence check"}
    if args.resume:
        check_saved(message_id)
        require(len(files()) == args.expected_count, "File count changed during deployment")
    else:
        before = files()
        request_id = str(uuid4())
        result = call(predict + "/predict", {
            "sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2,
        }, request_id)
        require(result["request_id"] == request_id, "Prediction request ID mismatch")
        # The prediction service generates a separate ID for the notification.
        for _ in range(50):
            if files() != before:
                break
            time.sleep(0.2)
        added = files() - before
        require(len(added) == 1, "Expected one notification from /predict")
        print(f"POST /predict request_id={request_id}, new file={next(iter(added)).name}")

        before = files()
        created = call(notify + "/notifications", payload)
        require(created["status"] == "created", "First delivery did not create the message")
        require(created["message_id"] == message_id, "Creation ID mismatch")
        expected = ROOT / "messages" / f"{message_id}.txt"
        require(files() == before | {expected} and expected not in before, "Wrong file set")
        print(f"POST /notifications created {expected.name}")
        check_saved(message_id)

    before = files()
    repeated = call(notify + "/notifications", payload)
    require(repeated["status"] == "duplicate", "Expected duplicate")
    require(repeated["message_id"] == message_id, "Duplicate ID mismatch")
    require(files() == before, "Duplicate changed the file set")
    check_saved(message_id)
    print(f"POST /notifications duplicate, files_before={len(before)}, files_after={len(files())}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", choices=("p14", "p15"))
    parser.add_argument("--message-id", type=UUID)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--expected-count", type=int)
    args = parser.parse_args()
    if args.resume and (args.message_id is None or args.expected_count is None):
        parser.error("--resume requires --message-id and --expected-count")
    verify(args)
