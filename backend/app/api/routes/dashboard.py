from app.core.auth import get_current_business
"""Dashboard overview routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.domain import PeriodKey
from app.schemas.common import ApiResponse, ResponseMeta
from app.schemas.dashboard import DashboardSummarySchema
from app.services.dashboard_service import get_dashboard_summary

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=ApiResponse[DashboardSummarySchema])
def read_dashboard_summary(
    period: PeriodKey = Query(
        default="30d",
        description="Reporting window for sample KPIs and chart data (7d, 30d, 6m, 1y).",
    ),
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[DashboardSummarySchema]:
    """Return aggregated dashboard metrics backed by local SQLite."""
    settings = get_settings()
    summary = get_dashboard_summary(db=db, business_id=business_id, period=period)
    return ApiResponse(
        data=summary,
        meta=ResponseMeta(
            is_sample_data=True,
            api_version=settings.app_version,
        ),
    )
