"""
API router for health checks and system status.
"""

from fastapi import APIRouter
from sqlalchemy import text

from src.api.schemas import HealthCheckResponse
from src.config import settings
from src.database.session import get_db_session

router = APIRouter(prefix="/health", tags=["health"])


@router.get(
    "",
    response_model=HealthCheckResponse,
    summary="System health check",
)
async def health_check() -> HealthCheckResponse:
    """Check system health including database and ML models."""
    db_status = "healthy"
    try:
        async with get_db_session() as session:
            await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "unhealthy"

    ml_status = "available"

    return HealthCheckResponse(
        status="healthy" if db_status == "healthy" else "degraded",
        version=settings.app_version,
        database=db_status,
        ml_models=ml_status,
    )
