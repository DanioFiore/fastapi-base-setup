"""Basic service health endpoints."""

from fastapi import APIRouter, Depends

from app.api.deps import get_settings_dep
from app.core import Settings

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", summary="Liveness probe")
def get_health(settings: Settings = Depends(get_settings_dep)) -> dict[str, str]:
    """Simple endpoint that reports the service health."""
    return {
        "status": "ok",
        "environment": settings.environment,
        "version": settings.version,
    }

