"""Dashboard aggregation service backed by local SQLite."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.mock_data import (
    SAMPLE_AI_INSIGHTS,
    SAMPLE_KPI_OVERRIDES,
    SAMPLE_NOTIFICATIONS,
)
from app.models.db_models import BusinessProfileModel, ActivityLogModel, ProductModel, RevenueSnapshotModel
from app.models.domain import PeriodKey
from app.schemas.dashboard import (
    ActivityItemSchema,
    DashboardSummarySchema,
    KpiMetricSchema,
    NotificationSchema,
    RevenuePointSchema,
    SampleInsightSchema,
)
from app.services.product_service import get_top_products


def get_dashboard_summary(db: Session, business_id: str, period: PeriodKey = "30d") -> DashboardSummarySchema:
    """Build overview dashboard summary combining live SQLite catalog & period snapshots."""
    period_kpis = SAMPLE_KPI_OVERRIDES[period]
    products = list(db.scalars(select(ProductModel).where(ProductModel.business_id == business_id)).all())
    active_products = sum(1 for p in products if p.status != "draft")
    draft_products = sum(1 for p in products if p.status == "draft")
    low_or_oos = sum(1 for p in products if p.status in {"low_stock", "out_of_stock"})

    kpis = [
        KpiMetricSchema(
            id="total_revenue",
            label="Total Revenue",
            value=float(period_kpis["revenue"]["value"]),
            formatted_value=str(period_kpis["revenue"]["formatted"]),
            change_percent=float(period_kpis["revenue"]["change"]),
            change_label=f"+{period_kpis['revenue']['change']}% vs prior period",
            trend="up",
            subtitle=str(period_kpis["revenue"]["subtitle"]),
        ),
        KpiMetricSchema(
            id="total_orders",
            label="Total Orders",
            value=float(period_kpis["orders"]["value"]),
            formatted_value=str(period_kpis["orders"]["formatted"]),
            change_percent=float(period_kpis["orders"]["change"]),
            change_label=f"+{period_kpis['orders']['change']}% vs prior period",
            trend="up",
            subtitle=str(period_kpis["orders"]["subtitle"]),
        ),
        KpiMetricSchema(
            id="total_products",
            label="Total Products",
            value=float(len(products)),
            formatted_value=str(len(products)),
            change_percent=float(active_products),
            change_label=f"{active_products} live · {draft_products} draft",
            trend="neutral",
            subtitle=f"{low_or_oos} need restock attention (SQLite)",
        ),
        KpiMetricSchema(
            id="estimated_profit",
            label="Estimated Profit",
            value=float(period_kpis["profit"]["value"]),
            formatted_value=str(period_kpis["profit"]["formatted"]),
            change_percent=float(period_kpis["profit"]["change"]),
            change_label=f"+{period_kpis['profit']['change']}% vs prior period",
            trend="up",
            subtitle=str(period_kpis["profit"]["subtitle"]),
        ),
    ]

    snapshots = db.scalars(
        select(RevenueSnapshotModel)
        .where(RevenueSnapshotModel.business_id == business_id, RevenueSnapshotModel.period == period)
        .order_by(RevenueSnapshotModel.sort_order.asc())
    ).all()
    revenue_series = [
        RevenuePointSchema(
            label=row.label,
            revenue=row.revenue,
            estimated_profit=row.estimated_profit,
            orders=row.orders,
        )
        for row in snapshots
    ]

    activity_rows = db.scalars(
        select(ActivityLogModel).where(ActivityLogModel.business_id == business_id).order_by(ActivityLogModel.created_at.desc()).limit(6)
    ).all()
    recent_activity = [
        ActivityItemSchema(
            id=row.id,
            type=row.event_type,  # type: ignore[arg-type]
            title=row.title,
            description=row.description,
            timestamp_label=row.timestamp_label,
            amount_label=row.amount_label,
        )
        for row in activity_rows
    ]

    sample_insights = [SampleInsightSchema.model_validate(item) for item in SAMPLE_AI_INSIGHTS]
    sample_notifications = [NotificationSchema.model_validate(item) for item in SAMPLE_NOTIFICATIONS]

    return DashboardSummarySchema(
        selected_period=period,
        kpis=kpis,
        revenue_series=revenue_series,
        top_products=get_top_products(db, business_id=business_id, limit=5),
        recent_activity=recent_activity,
        sample_insights=sample_insights,
        sample_notifications=sample_notifications,
        phase_notice=(
            "Phase 2 Local SQLite Mode: Products, activity logs, and profit scenarios persist locally. "
            "Seeded metrics and AI insight previews are fictional sample data; Gemini/Vertex AI is not connected yet."
        ),
    )
