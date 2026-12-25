"""Coordinate classification and notification independently of HTTP."""

import logging
from pathlib import Path
from uuid import uuid4

from src.model_service import ModelService
from .notifications.service import create_notification
from .notification_client import DeliveryError, NotificationClient
from .observability import emit


def predict_and_notify(service: ModelService, features: list[list[float]],
                       request_id: str, directory: Path, client: NotificationClient | None) -> tuple[dict, str]:
    """Repeated requests may share a trace ID but must not overwrite a notification."""
    result = service.predict(features)[0]
    message_id = str(uuid4())
    text = f"Прогноз Iris — {result['predicted_name']}."
    if client is None:
        create_notification(directory, message_id, f"Запрос {request_id}. {text}")
    else:
        destination = client.public_endpoint
        emit(logging.INFO, "notify_call", request_id, message_id=message_id,
             dependency=destination, timeout_seconds=client.timeout)
        try:
            outcome = client.send(message_id, text, request_id)
        except DeliveryError as exc:
            emit(logging.ERROR, "notify_error", request_id, message_id=message_id,
                 dependency=destination, status=exc.status, reason=exc.reason,
                 error_type="integration" if exc.status >= 500 else "user")
            raise
        emit(logging.INFO, "notify_result", request_id, message_id=message_id, outcome=outcome)
    return result, message_id
