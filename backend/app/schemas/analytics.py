"""Pydantic schemas for the Business Analytics dashboard endpoint."""

from typing import List, Optional

from pydantic import BaseModel

from app.models.domain import PeriodKey
from app.schemas.dashboard import RevenuePointSchema


class AnalyticsSummaryKpiSchema(BaseModel):
    """Aggregate KPI readout across live SQLite catalog + period series."""

    total_catalog_revenue: float
    total_units_sold: int
    average_margin_percent: float
    estimated_catalog_profit: float
    inventory_value_at_cost: float
    active_sku_count: int
    restock_alert_count: int


class CategoryPerformanceSchema(BaseModel):
    """Category rollup for BarChart."""

    category: str
    product_count: int
    units_sold: int
    revenue: float
    estimated_profit: float
    average_margin_percent: float


class ProductScatterPointSchema(BaseModel):
    """Scatter point mapping margin % vs. units sold per SKU."""

    id: str
    sku: str
    name: str
    category: str
    units_sold: int
    margin_percent: float
    revenue: float
    status: str


class StatusBreakdownSchema(BaseModel):
    """Inventory status count for Donut/Pie chart."""

    status: str
    label: str
    count: int
    share_percent: float


class BusinessAnalyticsSchema(BaseModel):
    """Aggregated payload returned by GET /api/analytics/overview."""

    selected_period: PeriodKey
    selected_category: Optional[str] = None
    available_categories: List[str]
    currency_symbol: str = "$"
    summary: AnalyticsSummaryKpiSchema
    trend_series: List[RevenuePointSchema]
    category_performance: List[CategoryPerformanceSchema]
    margin_volume_points: List[ProductScatterPointSchema]
    inventory_status: List[StatusBreakdownSchema]
    data_notice: str = (
        "Analytics are computed live from your local SQLite catalog (seeded with fictional sample data) "
        "and seeded period snapshots."
    )
