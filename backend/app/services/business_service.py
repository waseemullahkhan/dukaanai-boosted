"""Business profile service backed by SQLite."""

import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundError
from app.models.db_models import BusinessProfileModel
from app.schemas.business import BusinessProfileSchema


def get_business_profile(db: Session, business_id: str) -> BusinessProfileSchema:
    """Return the merchant profile stored in SQLite."""
    row = db.scalar(select(BusinessProfileModel).order_by(BusinessProfileModel.id.asc()).limit(1))
    if row is None:
        raise ResourceNotFoundError(resource="BusinessProfile", identifier="default")

    try:
        goals = json.loads(row.goals_json) if row.goals_json else []
    except json.JSONDecodeError:
        goals = []

    return BusinessProfileSchema(
        merchant_name=row.merchant_name,
        owner_initials=row.owner_initials,
        business_name=row.business_name,
        tagline=row.tagline,
        industry=row.industry,
        business_type=row.business_type,
        location=row.location,
        email=row.email,
        currency=row.currency,
        currency_symbol=row.currency_symbol,
        timezone=row.timezone,
        plan_label=row.plan_label,
        store_status=row.store_status,
        onboarding_phase=row.onboarding_phase,
        goals=goals,
        connected_integrations=[],
        is_sample_profile=row.is_sample_profile,
    )
