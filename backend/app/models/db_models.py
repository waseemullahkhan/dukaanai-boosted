"""SQLAlchemy ORM models for DukaanBoost AI Phase 2."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, JSON, Column, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)

def _generate_uuid() -> str:
    return uuid.uuid4().hex


class BusinessProfileModel(Base):
    """Stores the merchant workspace profile."""
    __tablename__ = "business_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    business_id: Mapped[str] = mapped_column(String(48), unique=True, index=True, nullable=False, default=_generate_uuid)
    
    merchant_name: Mapped[str] = mapped_column(String(120), nullable=False)
    owner_initials: Mapped[str] = mapped_column(String(6), nullable=False, default="AT")
    business_name: Mapped[str] = mapped_column(String(160), nullable=False)
    tagline: Mapped[str] = mapped_column(String(240), nullable=False, default="")
    industry: Mapped[str] = mapped_column(String(120), nullable=False)
    business_type: Mapped[str] = mapped_column(String(120), nullable=False)
    location: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, default="USD")
    currency_symbol: Mapped[str] = mapped_column(String(6), nullable=False, default="$")
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, default="UTC")
    plan_label: Mapped[str] = mapped_column(String(64), nullable=False, default="Phase 2 Local")
    store_status: Mapped[str] = mapped_column(String(80), nullable=False, default="Local SQLite (Demo)")
    onboarding_phase: Mapped[str] = mapped_column(String(80), nullable=False, default="Phase 2 â€” Core Modules")
    goals_json: Mapped[str] = mapped_column(Text, nullable=False, default="[]")
    is_sample_profile: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)


class UserBusinessMembershipModel(Base):
    """Maps Firebase users to businesses."""
    __tablename__ = "user_business_memberships"
    __table_args__ = (
        UniqueConstraint("firebase_uid", "business_id", name="uq_user_business"),
    )

    id: Mapped[str] = mapped_column(String(48), primary_key=True, default=_generate_uuid)
    firebase_uid: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    business_id: Mapped[str] = mapped_column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    role: Mapped[str] = mapped_column(String(40), nullable=False, default="admin")  # owner, admin, member
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="active")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)


class ProductModel(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    sku: Mapped[str] = mapped_column(String(40), index=True, nullable=False) # removed unique globally, maybe unique per business but keeping simple for migration
    name: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    price: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    unit_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    stock_quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    units_sold: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    revenue: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    margin_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    status: Mapped[str] = mapped_column(String(24), index=True, nullable=False, default="active")
    rating: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    trend_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    is_sample_data: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)


class RevenueSnapshotModel(Base):
    __tablename__ = "revenue_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    business_id: Mapped[str] = mapped_column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    period: Mapped[str] = mapped_column(String(10), index=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    label: Mapped[str] = mapped_column(String(32), nullable=False)
    revenue: Mapped[float] = mapped_column(Float, nullable=False)
    estimated_profit: Mapped[float] = mapped_column(Float, nullable=False)
    orders: Mapped[int] = mapped_column(Integer, nullable=False)


class ActivityLogModel(Base):
    __tablename__ = "activity_logs"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(24), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str] = mapped_column(String(320), nullable=False)
    timestamp_label: Mapped[str] = mapped_column(String(48), nullable=False, default="Just now")
    amount_label: Mapped[str | None] = mapped_column(String(40), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, index=True)


class ProfitScenarioModel(Base):
    __tablename__ = "profit_scenarios"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    product_id: Mapped[str | None] = mapped_column(String(48), nullable=True)
    selling_price: Mapped[float] = mapped_column(Float, nullable=False)
    unit_cost: Mapped[float] = mapped_column(Float, nullable=False)
    shipping_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    packaging_cost: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    platform_fee_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    payment_fee_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    fixed_fee: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    discount_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    ad_spend_per_unit: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    monthly_fixed_costs: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    target_units: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    net_profit_per_unit: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    net_margin_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    break_even_roas: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

class CampaignModel(Base):
    __tablename__ = "campaigns"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="Draft")
    platform: Mapped[str] = mapped_column(String(80), nullable=False)
    budget: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    spend: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    revenue: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    roas: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)


class CustomerModel(Base):
    __tablename__ = "customers"

    id: Mapped[str] = mapped_column(String(48), primary_key=True)
    business_id: Mapped[str] = mapped_column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False)
    segment: Mapped[str] = mapped_column(String(80), nullable=False, default="New")
    total_spent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    orders_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    last_order_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)

class AgentTaskModel(Base):
    __tablename__ = "agent_tasks"

    id = Column(String, primary_key=True)
    business_id = Column(String(48), ForeignKey("business_profiles.business_id"), index=True, nullable=False)
    request_query = Column(String, nullable=False)
    status = Column(String, default="pending")
    plan = Column(JSON, nullable=True)
    results = Column(JSON, nullable=True)
    errors = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=_utc_now)
    updated_at = Column(DateTime, default=_utc_now, onupdate=_utc_now)
