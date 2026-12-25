"""Synchronous dependency client for the worker-thread prediction handler."""

from dataclasses import dataclass
import math
import os

import httpx


class DeliveryError(Exception):
    def __init__(self, status: int, reason: str, notification: dict[str, str]):
        super().__init__(reason)
        self.status = status
        self.reason = reason
        self.notification = notification


@dataclass(frozen=True)
class NotificationClient:
    base_url: str
    timeout: float

    @classmethod
    def from_env(cls):
        url = os.getenv("NOTIFICATION_URL", "http://127.0.0.1:8001").rstrip("/")
        timeout = float(os.getenv("NOTIFICATION_TIMEOUT", "3"))
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("NOTIFICATION_TIMEOUT должен быть конечным положительным числом")
        return cls(url, timeout)

    def ready(self, request_id: str) -> bool:
        """Readiness never submits a notification or retries the dependency."""
        try:
            response = httpx.get(
                self.base_url + "/ready", headers={"X-Request-ID": request_id},
                timeout=min(self.timeout, 1.0), trust_env=False,
            )
            body = response.json()
            return response.status_code == 200 and isinstance(body, dict) and body.get("status") == "ready"
        except (httpx.RequestError, ValueError):
            return False

    @property
    def public_endpoint(self) -> str:
        """Only expose the origin and the fixed operation name in logs."""
        url = httpx.URL(self.base_url)
        return str(url.copy_with(userinfo=b"", path="/notifications", query=None, fragment=None))

    def send(self, message_id: str, text: str, request_id: str) -> str:
        """A successful HTTP code alone does not confirm the requested file."""
        # Preserve the exact outgoing body even if the acknowledgement never arrives.
        notification = {"message_id": message_id, "text": text}
        try:
            response = httpx.post(
                self.base_url + "/notifications",
                json=notification,
                headers={"X-Request-ID": request_id},
                timeout=self.timeout, trust_env=False,
            )
        except httpx.TimeoutException:
            raise DeliveryError(504, "notification_timeout", notification) from None
        except httpx.RequestError:
            raise DeliveryError(503, "notification_unreachable", notification) from None
        if response.status_code == 503:
            raise DeliveryError(503, "notification_service_unavailable", notification)
        if response.status_code == 409:
            raise DeliveryError(409, "message_conflict", notification)
        expected = {200: "duplicate", 201: "created"}.get(response.status_code)
        try:
            body = response.json()
        except ValueError:
            body = None
        if (not expected or not isinstance(body, dict) or body.get("status") != expected
                or body.get("filename") != f"{message_id}.txt" or body.get("message_id") != message_id):
            raise DeliveryError(502, "notification_invalid_response", notification)
        return expected
