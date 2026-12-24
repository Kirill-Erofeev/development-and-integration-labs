"""Coordinate classification and notification independently of HTTP."""

from pathlib import Path
from uuid import uuid4

from src.model_service import ModelService
from .notifications.service import create_notification


def predict_and_notify(service: ModelService, features: list[list[float]],
                       request_id: str, directory: Path) -> dict:
    """Repeated requests may share a trace ID but must not overwrite a notification."""
    result = service.predict(features)[0]
    message = f"Запрос {request_id}. Прогноз Iris — {result['predicted_name']}."
    create_notification(directory, str(uuid4()), message)
    return result
