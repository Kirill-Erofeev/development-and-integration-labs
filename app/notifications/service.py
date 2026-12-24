"""Store one UTF-8 notification per identifier without overwriting existing files."""

from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID


def create_notification(directory: Path, notification_id: str, message: str) -> Path:
    """Only canonical UUIDs can be used as filenames on every supported OS."""
    if not isinstance(notification_id, str) or str(UUID(notification_id)) != notification_id:
        raise ValueError("Ожидается UUID в каноническом формате")
    if not message.strip():
        raise ValueError("Текст уведомления не может быть пустым")
    stamp = datetime.now(timezone.utc).isoformat()
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{notification_id}.txt"
    with target.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(f"ID: {notification_id}\nUTC: {stamp}\n{message}\n")
    return target
