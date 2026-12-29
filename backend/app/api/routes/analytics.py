from app.core.auth import get_current_business
"""Business Analytics routes."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.domain import PeriodKey
from app.schemas.analytics import BusinessAnalyticsSchema
from app.schemas.common import ApiResponse, ResponseMeta
from app.services.analytics_service import get_business_analytics

router = APIRouter(prefix="/analytics", tags=["Business Analytics"])


@router.get("/overview", response_model=ApiResponse[BusinessAnalyticsSchema])
def read_business_analytics(
    period: PeriodKey = Query(
        default="30d",
        description="Reporting window for trend series (7d, 30d, 6m, 1y).",
    ),
    category: Optional[str] = Query(
        default=None,
        max_length=80,
        description="Optional category filter for SKU scatter and KPI summary.",
    ),
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[BusinessAnalyticsSchema]:
    """Return live catalog analytics and category performance from local SQLite."""
    settings = get_settings()
    analytics = get_business_analytics(db=db, business_id=business_id, period=period, category=category)
    return ApiResponse(
        data=analytics,
        meta=ResponseMeta(
            is_sample_data=True,
            api_version=settings.app_version,
        ),
    )
