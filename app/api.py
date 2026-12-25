from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.common import DEFAULT_MODEL_PATH, FEATURE_COLUMNS, PROJECT_ROOT
from src.model_service import ModelService
from src.request_id import (
    configure_prediction_logging,
    log_prediction,
)

from .prediction import predict_and_notify
from .notification_client import DeliveryError, NotificationClient
from .observability import install_observability
from .schemas import (
    HealthResponse, ModelInfoErrorResponse, ModelInfoResponse,
    PredictErrorResponse, PredictRequest, PredictResponse,
)


REQUEST_ID_HEADERS = {"X-Request-ID": {
    "description": "UUID запроса из ответа и лога",
    "schema": {"type": "string", "format": "uuid"},
}}
DELIVERY_HEADERS = {
    **REQUEST_ID_HEADERS,
    "X-Message-ID": {
        "description": "UUID при попытке отправки. Наличие заголовка не подтверждает доставку.",
        "schema": {"type": "string", "format": "uuid"},
    },
}


def create_app(model_path: Path | None = None) -> FastAPI:
    """Configure an application that loads its model during lifespan startup."""
    selected_model_path = (
        Path(model_path)
        if model_path is not None
        else Path(os.environ.get("ML_MODEL_PATH") or DEFAULT_MODEL_PATH)
    )

    notification_dir = Path(os.environ.get("NOTIFICATIONS_DIR") or PROJECT_ROOT / "var" / "notifications")

    mode = os.getenv("NOTIFICATION_MODE", "http")
    if mode not in {"local", "http"}:
        raise ValueError("Неизвестный режим доставки")
    notifications = NotificationClient.from_env() if mode == "http" else None

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        configure_prediction_logging()
        try:
            service = ModelService.load(selected_model_path)
        except Exception as exc:
            raise RuntimeError(
                f"Не удалось загрузить модель из {selected_model_path}: {exc}"
            ) from exc

        application.state.model_service = service
        try:
            yield
        finally:
            application.state.model_service = None

    application = FastAPI(
        title="API классификации ирисов",
        description="Предсказание класса Iris по четырём признакам сохранённой моделью.",
        lifespan=lifespan,
    )
    application.state.model_service = None

    install_observability(application)

    @application.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        # Echoing invalid NaN/Infinity inputs would make the error response invalid JSON.
        errors = [
            {key: error[key] for key in ("loc", "msg", "type")}
            for error in exc.errors()
        ]
        content = {"detail": errors}
        if hasattr(request.state, "request_id"):
            content["request_id"] = request.state.request_id
        return JSONResponse(status_code=422, content=content)

    @application.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        content = {"detail": exc.detail}
        if hasattr(request.state, "request_id"):
            content["request_id"] = request.state.request_id
        return JSONResponse(status_code=exc.status_code, content=content, headers=exc.headers)

    @application.get("/", response_class=FileResponse, include_in_schema=False)
    def index() -> FileResponse:
        return FileResponse(PROJECT_ROOT / "static" / "index.html", media_type="text/html")

    @application.get(
        "/health",
        response_model=HealthResponse,
        summary="Проверить состояние сервиса и готовность модели",
    )
    def health() -> HealthResponse:
        return HealthResponse(
            status="ok",
            model_loaded=application.state.model_service is not None,
        )

    @application.get("/ready", summary="Проверить зависимости", responses={503: {"description": "Сервис не готов"}})
    def ready(request: Request) -> JSONResponse:
        reason = None
        if application.state.model_service is None:
            reason = "model_unavailable"
        elif notifications is not None and not notifications.ready(request.state.trace):
            reason = "notification_service_unavailable"
            request.state.delivery_error = reason
        if reason:
            return JSONResponse({"status": "not_ready", "reason": reason}, status_code=503)
        return JSONResponse({"status": "ready"})

    @application.get(
        "/model-info",
        response_model=ModelInfoResponse,
        summary="Получить безопасный паспорт загруженной модели",
        responses={
            503: {"model": ModelInfoErrorResponse, "description": "Модель не загружена"},
            500: {"model": ModelInfoErrorResponse, "description": "Некорректные метаданные модели"},
        },
    )
    def model_info() -> ModelInfoResponse:
        service = application.state.model_service
        if service is None:
            raise HTTPException(status_code=503, detail="Модель не загружена")
        try:
            return ModelInfoResponse(**service.model_info())
        except (AttributeError, TypeError, ValueError):
            raise HTTPException(status_code=500, detail="Не удалось получить паспорт модели") from None

    @application.post(
        "/predict",
        response_model=PredictResponse,
        summary="Предсказать класс одного ириса",
        responses={
            200: {"headers": DELIVERY_HEADERS},
            400: {"model": PredictErrorResponse, "description": "Не удалось прочитать тело запроса", "headers": REQUEST_ID_HEADERS},
            422: {"model": PredictErrorResponse, "description": "Неверный запрос", "headers": REQUEST_ID_HEADERS},
            409: {"model": PredictErrorResponse, "description": "Конфликт уведомления", "headers": DELIVERY_HEADERS},
            502: {"model": PredictErrorResponse, "description": "Некорректный ответ уведомлений", "headers": DELIVERY_HEADERS},
            503: {"model": PredictErrorResponse, "description": "Зависимость недоступна", "headers": DELIVERY_HEADERS},
            504: {"model": PredictErrorResponse, "description": "Истекло время ожидания", "headers": DELIVERY_HEADERS},
            500: {"model": PredictErrorResponse, "description": "Не удалось выполнить прогноз", "headers": REQUEST_ID_HEADERS},
        },
    )
    def predict(
        payload: PredictRequest,
        request: Request,
        response: Response,
        x_request_id: str | None = Header(
            default=None,
            description="Один UUID длиной до 45 символов приводится к канонической записи. Иначе создаётся UUIDv4.",
        ),
    ) -> PredictResponse | JSONResponse:
        service = application.state.model_service
        if service is None:
            raise HTTPException(status_code=503, detail="Модель не готова к предсказанию")
        features = [[getattr(payload, column) for column in FEATURE_COLUMNS]]
        try:
            result, message_id = predict_and_notify(
                service, features, request.state.request_id, notification_dir, notifications,
            )
            prediction = PredictResponse(
                class_id=result["predicted_class"],
                class_name=result["predicted_name"],
                request_id=request.state.request_id,
            )
        except DeliveryError as exc:
            request.state.delivery_error = exc.reason
            return JSONResponse(
                status_code=exc.status,
                headers={"X-Message-ID": exc.notification["message_id"]},
                content={
                    "detail": exc.reason,
                    "request_id": request.state.request_id,
                    "notification": exc.notification,
                },
            )
        except Exception:
            # Keep internal estimator errors and input values out of the response and log.
            raise HTTPException(status_code=500, detail="Не удалось выполнить прогноз") from None
        log_prediction(request.state.request_id, result["predicted_name"])
        response.headers["X-Message-ID"] = message_id
        return prediction

    return application


app = create_app()
