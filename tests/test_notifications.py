from datetime import datetime
from uuid import UUID, uuid4

import pytest

from app.notifications.service import create_notification


def test_utf8_file(tmp_path):
    key = str(uuid4())
    path = create_notification(tmp_path, key, "Ирис — прогноз")
    assert path == tmp_path / f"{key}.txt"
    identifier, stamp, text = path.read_text(encoding="utf-8").splitlines()
    assert identifier == f"ID: {key}"
    assert datetime.fromisoformat(stamp.removeprefix("UTC: ")).utcoffset().total_seconds() == 0
    assert text == "Ирис — прогноз"
    with pytest.raises(FileExistsError):
        create_notification(tmp_path, key, "replacement")
    assert text in path.read_text(encoding="utf-8")


@pytest.mark.parametrize("key", ["../escape", r"..\escape", "/tmp/file", "CON", "a:b", ""])
def test_invalid_identifier_leaves_no_files(tmp_path, key):
    with pytest.raises(ValueError):
        create_notification(tmp_path, key, "test")
    assert not list(tmp_path.iterdir())


def test_notification_only_for_success(client, payload, isolated_notifications):
    assert client.post("/predict", json={}).status_code == 422
    assert not isolated_notifications.exists()
    trace = str(uuid4())
    for _ in range(2):
        result = client.post("/predict", headers={"X-Request-ID": trace}, json=payload)
        assert result.status_code == 200
    files = list(isolated_notifications.glob("*.txt"))
    assert len(files) == 2
    for path in files:
        assert UUID(path.stem).version == 4
        text = path.read_text(encoding="utf-8")
        assert trace in text and result.json()["class_name"] in text
