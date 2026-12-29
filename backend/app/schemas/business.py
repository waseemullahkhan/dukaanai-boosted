"""Pydantic schemas for business profile endpoints."""

from typing import List

from pydantic import BaseModel


class BusinessProfileSchema(BaseModel):
    """Merchant/store profile returned by GET /api/business/profile."""

    merchant_name: str
    owner_initials: str
    business_name: str
    tagline: str
    industry: str
    business_type: str
    location: str
    email: str
    currency: str
    currency_symbol: str
    timezone: str
    plan_label: str
    store_status: str
    onboarding_phase: str
    goals: List[str]
    connected_integrations: List[str]
    is_sample_profile: bool = True
