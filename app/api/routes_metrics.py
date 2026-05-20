from fastapi import APIRouter, Request

from app.config import get_settings
from app.monitoring.metrics import get_metrics as get_metrics_payload
from app.schemas.metrics import MetricsResponse


router = APIRouter(tags=["metrics"])


def _build_metrics_response(request: Request) -> MetricsResponse:
    settings = get_settings()
    return MetricsResponse(**get_metrics_payload(request.app.state.metrics, settings))


@router.get("/metrics", response_model=MetricsResponse)
def get_metrics(request: Request) -> MetricsResponse:
    return _build_metrics_response(request)
