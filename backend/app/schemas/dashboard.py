"""Pydantic schemas for the overview dashboard endpoint."""

from typing import List

from pydantic import BaseModel, Field

from app.models.domain import ActivityType, InsightImpact, PeriodKey, TrendDirection
from app.schemas.product import ProductSchema


class KpiMetricSchema(BaseModel):
    """Single KPI card payload."""

    id: str
    label: str
    value: float
    formatted_value: str
    change_percent: float
    change_label: str
    trend: TrendDirection
    subtitle: str


class RevenuePointSchema(BaseModel):
    """Time-series point for the revenue and profit chart."""

    label: str
    revenue: float
    estimated_profit: float
    orders: int


class ActivityItemSchema(BaseModel):
    """Recent store activity feed item."""

    id: str
    type: ActivityType
    title: str
    description: str
    timestamp_label: str
    amount_label: str | None = None


class SampleInsightSchema(BaseModel):
    """Static fictional preview insight (AI not connected in Phase 1)."""

    id: str
    category: str
    title: str
    summary: str
    impact: InsightImpact
    suggested_area: str
    is_sample_preview: bool = True


class NotificationSchema(BaseModel):
    """Sample notification entry for the header popover."""

    id: str
    title: str
    description: str
    time_label: str
    read: bool = False


class DashboardSummarySchema(BaseModel):
    """Aggregated payload returned by GET /api/dashboard/summary."""

    selected_period: PeriodKey
    available_periods: List[PeriodKey] = Field(default_factory=lambda: ["7d", "30d", "6m", "1y"])
    currency: str = "USD"
    currency_symbol: str = "$"
    kpis: List[KpiMetricSchema]
    revenue_series: List[RevenuePointSchema]
    top_products: List[ProductSchema]
    recent_activity: List[ActivityItemSchema]
    sample_insights: List[SampleInsightSchema]
    sample_notifications: List[NotificationSchema]
    phase_notice: str = (
        "Phase 1 Foundation: All metrics, insights, and notifications are fictional sample data. "
        "AI agents and live store integrations are not connected yet."
    )
