"""Coordinate classification and notification independently of HTTP."""

from pathlib import Path
from uuid import uuid4

from src.model_service import ModelService
from .notifications.service import create_notification
from .notification_client import NotificationClient


def predict_and_notify(service: ModelService, features: list[list[float]],
                       request_id: str, directory: Path, client: NotificationClient | None) -> dict:
    """Repeated requests may share a trace ID but must not overwrite a notification."""
    result = service.predict(features)[0]
    message_id = str(uuid4())
    text = f"Прогноз Iris — {result['predicted_name']}."
    if client is None:
        create_notification(directory, message_id, f"Запрос {request_id}. {text}")
    else:
        client.send(message_id, text, request_id)
    return result
