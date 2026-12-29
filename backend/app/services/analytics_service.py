"""Business Analytics aggregation service reading live SQLite records."""

from collections import defaultdict
from typing import Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.db_models import BusinessProfileModel, ProductModel, RevenueSnapshotModel
from app.models.domain import PeriodKey
from app.schemas.analytics import (
    AnalyticsSummaryKpiSchema,
    BusinessAnalyticsSchema,
    CategoryPerformanceSchema,
    ProductScatterPointSchema,
    StatusBreakdownSchema,
)
from app.schemas.dashboard import RevenuePointSchema

STATUS_LABELS: Dict[str, str] = {
    "active": "In Stock",
    "low_stock": "Low Stock",
    "out_of_stock": "Out of Stock",
    "draft": "Draft",
}


def get_business_analytics(db: Session,
    business_id: str,
    period: PeriodKey = "30d",
    category: Optional[str] = None,
) -> BusinessAnalyticsSchema:
    """Compute live catalog analytics, category rollups, and period trends from SQLite."""
    all_products = list(db.scalars(select(ProductModel).where(ProductModel.business_id == business_id)).all())
    available_categories = sorted({p.category for p in all_products})

    active_category: Optional[str] = None
    filtered_products: List[ProductModel] = all_products
    if category and category.lower() != "all":
        cat_match = next(
            (c for c in available_categories if c.lower() == category.strip().lower()),
            None,
        )
        if cat_match:
            active_category = cat_match
            filtered_products = [p for p in all_products if p.category == cat_match]
        else:
            active_category = category.strip()
            filtered_products = []

    total_catalog_revenue = round(sum(p.revenue for p in filtered_products), 2)
    total_units_sold = sum(p.units_sold for p in filtered_products)
    estimated_catalog_profit = round(
        sum((p.price - p.unit_cost) * p.units_sold for p in filtered_products), 2
    )
    inventory_value_at_cost = round(
        sum(p.unit_cost * p.stock_quantity for p in filtered_products), 2
    )
    average_margin = (
        round(sum(p.margin_percent for p in filtered_products) / len(filtered_products), 1)
        if filtered_products
        else 0.0
    )
    active_sku_count = sum(1 for p in filtered_products if p.status != "draft")
    restock_alert_count = sum(
        1 for p in filtered_products if p.status in {"low_stock", "out_of_stock"}
    )

    summary = AnalyticsSummaryKpiSchema(
        total_catalog_revenue=total_catalog_revenue,
        total_units_sold=total_units_sold,
        average_margin_percent=average_margin,
        estimated_catalog_profit=estimated_catalog_profit,
        inventory_value_at_cost=inventory_value_at_cost,
        active_sku_count=active_sku_count,
        restock_alert_count=restock_alert_count,
    )

    # Category rollups (always across full catalog so comparisons stay meaningful)
    cat_buckets: Dict[str, List[ProductModel]] = defaultdict(list)
    for item in all_products:
        cat_buckets[item.category].append(item)

    category_performance: List[CategoryPerformanceSchema] = []
    for cat_name in sorted(cat_buckets.keys()):
        items = cat_buckets[cat_name]
        cat_rev = round(sum(i.revenue for i in items), 2)
        cat_profit = round(sum((i.price - i.unit_cost) * i.units_sold for i in items), 2)
        cat_margin = round(sum(i.margin_percent for i in items) / len(items), 1) if items else 0.0
        category_performance.append(
            CategoryPerformanceSchema(
                category=cat_name,
                product_count=len(items),
                units_sold=sum(i.units_sold for i in items),
                revenue=cat_rev,
                estimated_profit=cat_profit,
                average_margin_percent=cat_margin,
            )
        )
    category_performance.sort(key=lambda c: c.revenue, reverse=True)

    # Margin vs Volume scatter plot
    margin_volume_points = [
        ProductScatterPointSchema(
            id=p.id,
            sku=p.sku,
            name=p.name,
            category=p.category,
            units_sold=p.units_sold,
            margin_percent=p.margin_percent,
            revenue=p.revenue,
            status=p.status,
        )
        for p in filtered_products
    ]

    # Inventory status distribution
    status_counts: Dict[str, int] = {k: 0 for k in STATUS_LABELS}
    for p in filtered_products:
        status_counts[p.status] = status_counts.get(p.status, 0) + 1

    denom = len(filtered_products) or 1
    inventory_status = [
        StatusBreakdownSchema(
            status=key,
            label=label,
            count=status_counts.get(key, 0),
            share_percent=round((status_counts.get(key, 0) / denom) * 100.0, 1)
            if filtered_products
            else 0.0,
        )
        for key, label in STATUS_LABELS.items()
    ]

    # Trend series from SQLite snapshots
    snapshots = db.scalars(
        select(RevenueSnapshotModel)
        .where(RevenueSnapshotModel.business_id == business_id, RevenueSnapshotModel.period == period)
        .order_by(RevenueSnapshotModel.sort_order.asc())
    ).all()
    trend_series = [
        RevenuePointSchema(
            label=row.label,
            revenue=row.revenue,
            estimated_profit=row.estimated_profit,
            orders=row.orders,
        )
        for row in snapshots
    ]

    return BusinessAnalyticsSchema(
        selected_period=period,
        selected_category=active_category,
        available_categories=available_categories,
        summary=summary,
        trend_series=trend_series,
        category_performance=category_performance,
        margin_volume_points=margin_volume_points,
        inventory_status=inventory_status,
    )
