"""Pydantic schemas for the Profit Calculator and saved scenarios."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class ProfitCalculationInputSchema(BaseModel):
    """Inputs for unit economics & break-even calculation."""

    selling_price: float = Field(..., gt=0, le=1_000_000)
    unit_cost: float = Field(..., ge=0, le=1_000_000)
    shipping_cost: float = Field(default=0.0, ge=0, le=100_000)
    packaging_cost: float = Field(default=0.0, ge=0, le=100_000)
    platform_fee_percent: float = Field(default=0.0, ge=0, le=50)
    payment_fee_percent: float = Field(default=0.0, ge=0, le=50)
    fixed_fee: float = Field(default=0.0, ge=0, le=10_000)
    discount_percent: float = Field(default=0.0, ge=0, le=95)
    ad_spend_per_unit: float = Field(default=0.0, ge=0, le=1_000_000)
    monthly_fixed_costs: float = Field(default=0.0, ge=0, le=10_000_000)
    target_units: int = Field(default=100, ge=1, le=10_000_000)


class CostBreakdownItemSchema(BaseModel):
    """Single slice of unit price breakdown for charting."""

    label: str
    amount: float
    percent_of_price: float
    color_key: str


class ProfitCalculationResultSchema(BaseModel):
    """Computed profitability metrics returned by POST /api/profit/calculate."""

    effective_price: float
    discount_amount: float
    platform_fee: float
    payment_fee: float
    fixed_fee: float
    total_fees: float
    variable_costs_before_ads: float
    total_cost_per_unit: float
    contribution_before_ads: float
    contribution_margin_percent: float
    net_profit_per_unit: float
    net_margin_percent: float
    break_even_roas: Optional[float] = None
    max_cpa_break_even: float
    break_even_units_monthly: Optional[int] = None
    projected_monthly_revenue: float
    projected_monthly_profit: float
    is_profitable: bool
    breakdown: List[CostBreakdownItemSchema]


class ProfitScenarioCreateSchema(ProfitCalculationInputSchema):
    """Payload to save a calculator scenario to SQLite."""

    name: str = Field(..., min_length=2, max_length=120)
    product_id: Optional[str] = Field(default=None, max_length=48)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Scenario name must be at least 2 characters.")
        return cleaned


class ProfitScenarioSchema(ProfitCalculationInputSchema):
    """Saved scenario record read from SQLite."""

    id: str
    name: str
    product_id: Optional[str] = None
    net_profit_per_unit: float
    net_margin_percent: float
    break_even_roas: Optional[float] = None
    created_at: datetime


class ProfitScenarioListSchema(BaseModel):
    """List of saved calculator scenarios."""

    items: List[ProfitScenarioSchema]
    total_count: int

class ProfitRecommendationSchema(BaseModel):
    """AI Pricing and Margin Recommendation."""
    recommendation_text: str
    proposed_selling_price: float
    explanation_of_assumptions: str
    is_mock: bool
