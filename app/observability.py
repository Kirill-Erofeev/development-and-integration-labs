"""Bounded metric labels and correlation for the prediction API."""

from datetime import datetime, timezone
from ipaddress import ip_address
import json
import logging
import os
from time import perf_counter

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Histogram, generate_latest

from src.request_id import log_prediction_error, resolve_request_id


METHODS = {"GET", "HEAD", "OPTIONS", "POST", "PUT", "DELETE", "PATCH"}
logger = logging.Logger("predict", level=logging.INFO)
logger.addHandler(logging.StreamHandler())


def emit(level: int, event: str, request_id: str, **fields) -> None:
    logger.log(level, json.dumps({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": logging.getLevelName(level), "service": "predict",
        "event": event, "request_id": request_id, **fields,
    }))


def install_observability(api: FastAPI) -> None:
    """Use a separate registry per app so tests and restarts never share counters."""
    logger.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
    registry = CollectorRegistry()
    http = Counter("api_http_requests_total", "Completed HTTP requests.",
                   ("service", "route", "method", "status_class"), registry=registry)
    duration = Histogram("api_http_request_duration_seconds", "HTTP request duration in seconds.",
                         ("service", "route", "method"), registry=registry)

    @api.get("/metrics", include_in_schema=False)
    def metrics(request: Request):
        try:
            local = request.client and ip_address(request.client.host).is_loopback
        except ValueError:
            local = False
        if not local:
            raise HTTPException(403, "Метрики доступны только локально.")
        return Response(generate_latest(registry), headers={"Content-Type": CONTENT_TYPE_LATEST})

    @api.middleware("http")
    async def observe(request: Request, call_next):
        started = perf_counter()
        incoming = request.headers.getlist("X-Request-ID")
        trace = resolve_request_id(incoming[0] if len(incoming) == 1 else None)
        predict = request.method == "POST" and request.url.path == "/predict"
        request.state.trace = trace
        if predict:
            request.state.request_id = trace
            emit(logging.INFO, "request_started", trace, method="POST", path="/predict")
        method = request.method if request.method in METHODS else "OTHER"
        try:
            response = await call_next(request)
        except Exception:
            content = {"detail": "internal_error"}
            if predict:
                content["request_id"] = trace
            response = JSONResponse(content, status_code=500)
        response.headers["X-Request-ID"] = trace
        status = response.status_code
        elapsed = perf_counter() - started
        route = getattr(request.scope.get("route"), "path", "unmatched")
        http.labels("predict", route, method, f"{status // 100}xx").inc()
        duration.labels("predict", route, method).observe(elapsed)
        fields = {}
        if status >= 400:
            if predict:
                log_prediction_error(trace, status)
            dependency = getattr(request.state, "delivery_error", None)
            fields["error_type"] = "user" if status < 500 else "integration" if dependency else "program"
            fields["reason"] = dependency or ("invalid_input" if status == 422 else "http_error")
        emit(logging.ERROR if status >= 400 else logging.INFO, "request_finished", trace,
             method=method, path=route, status=status, duration_ms=round(elapsed * 1000, 3), **fields)
        return response
