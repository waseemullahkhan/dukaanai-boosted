"""Idempotent seeding of fictional sample data into local SQLite."""

import json
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.data.mock_data import (
    SAMPLE_BUSINESS_PROFILE,
    SAMPLE_PRODUCTS,
    SAMPLE_RECENT_ACTIVITY,
    SAMPLE_REVENUE_SERIES,
)
from app.models.db_models import (
    ActivityLogModel,
    BusinessProfileModel,
    ProductModel,
    ProfitScenarioModel,
    RevenueSnapshotModel,
    CampaignModel,
    CustomerModel,
)


def seed_sample_database(db: Session) -> None:
    """Populate tables with fictional sample data if they are empty."""
    has_profile = db.scalar(select(func.count(BusinessProfileModel.id))) or 0
    if has_profile == 0:
        profile = SAMPLE_BUSINESS_PROFILE
        db.add(
            BusinessProfileModel(
                business_id="biz-demo-workspace-001",
                merchant_name=str(profile["merchant_name"]),
                owner_initials=str(profile["owner_initials"]),
                business_name=str(profile["business_name"]),
                tagline=str(profile["tagline"]),
                industry=str(profile["industry"]),
                business_type=str(profile["business_type"]),
                location=str(profile["location"]),
                email=str(profile["email"]),
                currency=str(profile["currency"]),
                currency_symbol=str(profile["currency_symbol"]),
                timezone=str(profile["timezone"]),
                plan_label="Phase 2 Local Sandbox",
                store_status="Local SQLite (Demo Data)",
                onboarding_phase="Phase 2 — Core Modules",
                goals_json=json.dumps(profile["goals"]),
                is_sample_profile=True,
            )
        )
        db.commit()

    profile_obj = db.scalar(select(BusinessProfileModel).limit(1))
    if not profile_obj:
        return
    b_id = profile_obj.business_id

    has_products = db.scalar(select(func.count(ProductModel.id))) or 0
    if has_products == 0:
        for item in SAMPLE_PRODUCTS:
            db.add(
                ProductModel(
                    id=item.id,
                    business_id=b_id,
                    sku=item.sku,
                    name=item.name,
                    category=item.category,
                    description=f"Fictional sample catalog item ({item.category}) for Phase 2 preview.",
                    price=item.price,
                    unit_cost=item.unit_cost,
                    stock_quantity=item.stock_quantity,
                    units_sold=item.units_sold,
                    revenue=item.revenue,
                    margin_percent=item.margin_percent,
                    status=item.status,
                    rating=item.rating,
                    trend_percent=item.trend_percent,
                    is_sample_data=True,
                )
            )

    has_snapshots = db.scalar(select(func.count(RevenueSnapshotModel.id))) or 0
    if has_snapshots == 0:
        for period, points in SAMPLE_REVENUE_SERIES.items():
            for idx, pt in enumerate(points):
                db.add(
                    RevenueSnapshotModel(
                        business_id=b_id,
                        period=period,
                        sort_order=idx,
                        label=str(pt["label"]),
                        revenue=float(pt["revenue"]),
                        estimated_profit=float(pt["estimated_profit"]),
                        orders=int(pt["orders"]),
                    )
                )

    has_activity = db.scalar(select(func.count(ActivityLogModel.id))) or 0
    if has_activity == 0:
        base_time = datetime.now(timezone.utc)
        for idx, act in enumerate(SAMPLE_RECENT_ACTIVITY):
            db.add(
                ActivityLogModel(
                    id=str(act["id"]),
                    business_id=b_id,
                    event_type=str(act["type"]),
                    title=str(act["title"]),
                    description=str(act["description"]),
                    timestamp_label=str(act["timestamp_label"]),
                    amount_label=str(act["amount_label"]) if act["amount_label"] is not None else None,
                    created_at=base_time - timedelta(minutes=(idx + 1) * 35),
                )
            )

    has_scenarios = db.scalar(select(func.count(ProfitScenarioModel.id))) or 0
    if has_scenarios == 0:
        db.add_all(
            [
                ProfitScenarioModel(
                    id="scen-001",
                    business_id=b_id,
                    name="Throw Blanket — Paid Social (Sample)",
                    product_id="prod-001",
                    selling_price=64.0,
                    unit_cost=26.5,
                    shipping_cost=6.0,
                    packaging_cost=2.2,
                    platform_fee_percent=2.0,
                    payment_fee_percent=2.9,
                    fixed_fee=0.3,
                    discount_percent=10.0,
                    ad_spend_per_unit=8.0,
                    monthly_fixed_costs=1200.0,
                    target_units=180,
                    net_profit_per_unit=11.48,
                    net_margin_percent=19.93,
                    break_even_roas=2.96,
                ),
                ProfitScenarioModel(
                    id="scen-002",
                    business_id=b_id,
                    name="Soy Wax Candle — Organic Launch (Sample)",
                    product_id="prod-003",
                    selling_price=28.0,
                    unit_cost=9.2,
                    shipping_cost=4.5,
                    packaging_cost=1.5,
                    platform_fee_percent=0.0,
                    payment_fee_percent=2.9,
                    fixed_fee=0.3,
                    discount_percent=0.0,
                    ad_spend_per_unit=2.5,
                    monthly_fixed_costs=600.0,
                    target_units=250,
                    net_profit_per_unit=9.19,
                    net_margin_percent=32.82,
                    break_even_roas=2.40,
                ),
            ]
        )

    
    # ---------------------------------------------------------
    # Phase 3 Seed Data
    # ---------------------------------------------------------
    
    existing_campaign = db.scalar(select(func.count(CampaignModel.id))) or 0
    if existing_campaign == 0:
        campaigns = [
            CampaignModel(
                id=str(uuid4()),
                business_id=b_id,
                name="Summer Launch - Meta",
                status="Active",
                platform="Facebook/Instagram",
                budget=500.0,
                spend=150.0,
                revenue=600.0,
                roas=4.0
            ),
            CampaignModel(
                id=str(uuid4()),
                business_id=b_id,
                name="Retargeting - Google",
                status="Draft",
                platform="Google Ads",
                budget=300.0,
                spend=0.0,
                revenue=0.0,
                roas=0.0
            )
        ]
        db.bulk_save_objects(campaigns)

    existing_customer = db.scalar(select(func.count(CustomerModel.id))) or 0
    if existing_customer == 0:
        customers = [
            CustomerModel(id=str(uuid4()), business_id=b_id, name="Alice Smith", email="alice@example.com", segment="VIP", total_spent=450.0, orders_count=5),
            CustomerModel(id=str(uuid4()), business_id=b_id, name="Bob Jones", email="bob@example.com", segment="At-Risk", total_spent=120.0, orders_count=1),
            CustomerModel(id=str(uuid4()), business_id=b_id, name="Charlie Brown", email="charlie@example.com", segment="New", total_spent=45.0, orders_count=1)
        ]
        db.bulk_save_objects(customers)
        
    db.commit()
