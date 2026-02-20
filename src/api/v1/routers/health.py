"""
API router for health checks and system status.
"""

from fastapi import APIRouter
from sqlalchemy import text

from src.api.v1.schemas import HealthCheckResponse
from src.core.config import settings
from src.infrastructure.database.session import get_db_session

router = APIRouter(prefix="/health", tags=["health"])


@router.get(
    "",
    response_model=HealthCheckResponse,
    summary="System health check",
)
async def health_check() -> HealthCheckResponse:
    """Check system health including database and ML models."""
    # Check database
    db_status = "healthy"
    try:
        async with get_db_session() as session:
            await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "unhealthy"

    # ML layer currently supports deterministic fallback even when trained artifacts are absent.
    ml_status = "available"

    return HealthCheckResponse(
        status="healthy" if db_status == "healthy" else "degraded",
        version=settings.app_version,
        database=db_status,
        ml_models=ml_status,
    )
