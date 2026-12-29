"""Unit economics & break-even calculator service with SQLite scenario storage."""

import math
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundError
from app.models.db_models import BusinessProfileModel, ProfitScenarioModel
from app.schemas.profit import (
    CostBreakdownItemSchema,
    ProfitCalculationInputSchema,
    ProfitCalculationResultSchema,
    ProfitScenarioCreateSchema,
    ProfitScenarioListSchema,
    ProfitScenarioSchema,
)


def calculate_profit_metrics(payload: ProfitCalculationInputSchema) -> ProfitCalculationResultSchema:
    """Compute unit economics, margins, break-even ROAS, and monthly projections."""
    discount_amount = payload.selling_price * (payload.discount_percent / 100.0)
    effective_price = max(payload.selling_price - discount_amount, 0.0)

    platform_fee = effective_price * (payload.platform_fee_percent / 100.0)
    payment_fee = effective_price * (payload.payment_fee_percent / 100.0)
    fixed_fee = payload.fixed_fee
    total_fees = platform_fee + payment_fee + fixed_fee

    variable_costs_before_ads = (
        payload.unit_cost + payload.shipping_cost + payload.packaging_cost + total_fees
    )
    contribution_before_ads = effective_price - variable_costs_before_ads
    total_cost_per_unit = variable_costs_before_ads + payload.ad_spend_per_unit
    net_profit_per_unit = effective_price - total_cost_per_unit

    if effective_price > 0:
        contribution_margin_percent = (contribution_before_ads / effective_price) * 100.0
        net_margin_percent = (net_profit_per_unit / effective_price) * 100.0
    else:
        contribution_margin_percent = 0.0
        net_margin_percent = 0.0

    break_even_roas = (
        round(effective_price / contribution_before_ads, 2)
        if contribution_before_ads > 0 and effective_price > 0
        else None
    )
    max_cpa_break_even = round(max(contribution_before_ads, 0.0), 2)

    if payload.monthly_fixed_costs > 0 and net_profit_per_unit > 0:
        break_even_units_monthly = math.ceil(payload.monthly_fixed_costs / net_profit_per_unit)
    elif payload.monthly_fixed_costs == 0:
        break_even_units_monthly = 0
    else:
        break_even_units_monthly = None

    projected_monthly_revenue = effective_price * payload.target_units
    projected_monthly_profit = (net_profit_per_unit * payload.target_units) - payload.monthly_fixed_costs

    def _pct(amount: float) -> float:
        if effective_price <= 0:
            return 0.0
        return round((amount / effective_price) * 100.0, 1)

    breakdown = [
        CostBreakdownItemSchema(
            label="Product Cost (COGS)",
            amount=round(payload.unit_cost, 2),
            percent_of_price=_pct(payload.unit_cost),
            color_key="indigo",
        ),
        CostBreakdownItemSchema(
            label="Shipping & Packaging",
            amount=round(payload.shipping_cost + payload.packaging_cost, 2),
            percent_of_price=_pct(payload.shipping_cost + payload.packaging_cost),
            color_key="sky",
        ),
        CostBreakdownItemSchema(
            label="Platform & Payment Fees",
            amount=round(total_fees, 2),
            percent_of_price=_pct(total_fees),
            color_key="amber",
        ),
        CostBreakdownItemSchema(
            label="Ad Spend / CPA",
            amount=round(payload.ad_spend_per_unit, 2),
            percent_of_price=_pct(payload.ad_spend_per_unit),
            color_key="violet",
        ),
        CostBreakdownItemSchema(
            label="Net Profit" if net_profit_per_unit >= 0 else "Net Loss",
            amount=round(net_profit_per_unit, 2),
            percent_of_price=_pct(net_profit_per_unit),
            color_key="emerald" if net_profit_per_unit >= 0 else "rose",
        ),
    ]

    return ProfitCalculationResultSchema(
        effective_price=round(effective_price, 2),
        discount_amount=round(discount_amount, 2),
        platform_fee=round(platform_fee, 2),
        payment_fee=round(payment_fee, 2),
        fixed_fee=round(fixed_fee, 2),
        total_fees=round(total_fees, 2),
        variable_costs_before_ads=round(variable_costs_before_ads, 2),
        total_cost_per_unit=round(total_cost_per_unit, 2),
        contribution_before_ads=round(contribution_before_ads, 2),
        contribution_margin_percent=round(contribution_margin_percent, 2),
        net_profit_per_unit=round(net_profit_per_unit, 2),
        net_margin_percent=round(net_margin_percent, 2),
        break_even_roas=break_even_roas,
        max_cpa_break_even=max_cpa_break_even,
        break_even_units_monthly=break_even_units_monthly,
        projected_monthly_revenue=round(projected_monthly_revenue, 2),
        projected_monthly_profit=round(projected_monthly_profit, 2),
        is_profitable=net_profit_per_unit > 0,
        breakdown=breakdown,
    )


def _to_scenario_schema(row: ProfitScenarioModel) -> ProfitScenarioSchema:
    return ProfitScenarioSchema(
        id=row.id,
        name=row.name,
        product_id=row.product_id,
        selling_price=row.selling_price,
        unit_cost=row.unit_cost,
        shipping_cost=row.shipping_cost,
        packaging_cost=row.packaging_cost,
        platform_fee_percent=row.platform_fee_percent,
        payment_fee_percent=row.payment_fee_percent,
        fixed_fee=row.fixed_fee,
        discount_percent=row.discount_percent,
        ad_spend_per_unit=row.ad_spend_per_unit,
        monthly_fixed_costs=row.monthly_fixed_costs,
        target_units=row.target_units,
        net_profit_per_unit=row.net_profit_per_unit,
        net_margin_percent=row.net_margin_percent,
        break_even_roas=row.break_even_roas,
        created_at=row.created_at,
    )


def list_scenarios(db: Session, business_id: str) -> ProfitScenarioListSchema:
    """Return all saved profit scenarios newest first."""
    rows = db.scalars(
        select(ProfitScenarioModel).where(ProfitScenarioModel.business_id == business_id).order_by(ProfitScenarioModel.created_at.desc())
    ).all()
    return ProfitScenarioListSchema(
        items=[_to_scenario_schema(row) for row in rows],
        total_count=len(rows),
    )


def create_scenario(db: Session, business_id: str, payload: ProfitScenarioCreateSchema) -> ProfitScenarioSchema:
    """Compute metrics and save a scenario to SQLite."""
    computed = calculate_profit_metrics(payload)
    row = ProfitScenarioModel(
        business_id=business_id,
        id=f"scen-{uuid.uuid4().hex[:8]}",
        name=payload.name,
        product_id=payload.product_id,
        selling_price=round(payload.selling_price, 2),
        unit_cost=round(payload.unit_cost, 2),
        shipping_cost=round(payload.shipping_cost, 2),
        packaging_cost=round(payload.packaging_cost, 2),
        platform_fee_percent=round(payload.platform_fee_percent, 2),
        payment_fee_percent=round(payload.payment_fee_percent, 2),
        fixed_fee=round(payload.fixed_fee, 2),
        discount_percent=round(payload.discount_percent, 2),
        ad_spend_per_unit=round(payload.ad_spend_per_unit, 2),
        monthly_fixed_costs=round(payload.monthly_fixed_costs, 2),
        target_units=payload.target_units,
        net_profit_per_unit=computed.net_profit_per_unit,
        net_margin_percent=computed.net_margin_percent,
        break_even_roas=computed.break_even_roas,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return _to_scenario_schema(row)


def delete_scenario(db: Session, business_id: str, scenario_id: str) -> dict[str, str]:
    """Delete a saved profit scenario by ID."""
    row = db.scalar(select(ProfitScenarioModel).where(ProfitScenarioModel.id == scenario_id, ProfitScenarioModel.business_id == business_id))
    if row is None:
        raise ResourceNotFoundError(resource="ProfitScenario", identifier=scenario_id)
    name = row.name
    db.delete(row)
    db.commit()
    return {"deleted_id": scenario_id, "deleted_name": name}
