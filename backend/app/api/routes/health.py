"""Health check route."""

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.schemas.common import ApiResponse, HealthStatus, ResponseMeta

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=ApiResponse[HealthStatus])
def health_check(db: Session = Depends(get_db)) -> ApiResponse[HealthStatus]:
    """Return service and local SQLite health metadata."""
    settings = get_settings()
    db_ok = True
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        db_ok = False

    payload = HealthStatus(
        status="ok" if db_ok else "degraded",
        service=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
        data_mode="sql" if not settings.is_sqlite else "sqlite_sample",
        database_dialect="sqlite" if settings.is_sqlite else "postgresql",
        database_connected=db_ok,
        ai_connected=False,
    )
    
    notice = (
        "Service is healthy. Connected to Cloud SQL PostgreSQL." 
        if not settings.is_sqlite else 
        "Service is healthy. Using local SQLite seeded with fictional sample data."
    )
    
    return ApiResponse(
        data=payload,
        meta=ResponseMeta(
            is_sample_data=settings.is_sqlite,
            data_notice=notice,
            api_version=settings.app_version,
        ),
    )
