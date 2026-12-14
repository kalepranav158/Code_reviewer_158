"""Health check endpoints."""

from app.api.schemas.common import HealthResponse
from app.core.config import Settings, get_settings
from app.infrastructure.database.session import get_db
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse, summary="Service and dependency health")
def health_check(
    settings: Settings = Depends(get_settings),
    db: Session = Depends(get_db),
) -> HealthResponse:
    """Verify API readiness and database connectivity."""
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_status = "unavailable"

    return HealthResponse(
        status="ok" if db_status == "ok" else "degraded",
        app_name=settings.app_name,
        environment=settings.app_env,
        database=db_status,
        llm_provider=settings.llm_provider,
        llm_model=settings.ollama_model,
    )
