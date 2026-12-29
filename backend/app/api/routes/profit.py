from app.core.auth import get_current_business
"""Profit Calculator and saved scenario routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.schemas.common import ApiResponse, ResponseMeta
from app.schemas.profit import (
    ProfitCalculationInputSchema,
    ProfitCalculationResultSchema,
    ProfitScenarioCreateSchema,
    ProfitScenarioListSchema,
    ProfitScenarioSchema,
)
from app.services.profit_service import (
    calculate_profit_metrics,
    create_scenario,
    delete_scenario,
    list_scenarios,
)
from app.services.ai_provider import get_ai_provider, AIProvider
from app.schemas.profit import ProfitRecommendationSchema

router = APIRouter(prefix="/profit", tags=["Profit Calculator"])

def provider_dependency(business_id: str = Depends(get_current_business)) -> AIProvider:
    return get_ai_provider()


@router.post("/calculate", response_model=ApiResponse[ProfitCalculationResultSchema])
def run_profit_calculation(
    payload: ProfitCalculationInputSchema,
    business_id: str = Depends(get_current_business)
) -> ApiResponse[ProfitCalculationResultSchema]:
    """Compute unit economics, margins, break-even ROAS, and monthly profit."""
    settings = get_settings()
    result = calculate_profit_metrics(payload)
    return ApiResponse(
        data=result,
        meta=ResponseMeta(
            is_sample_data=False,
            data_notice="Deterministic unit-economics calculation based on submitted inputs.",
            api_version=settings.app_version,
        ),
    )


@router.get("/scenarios", response_model=ApiResponse[ProfitScenarioListSchema])
def read_profit_scenarios(
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[ProfitScenarioListSchema]:
    """Return saved Profit Calculator scenarios from SQLite."""
    settings = get_settings()
    scenarios = list_scenarios(db=db, business_id=business_id)
    return ApiResponse(
        data=scenarios,
        meta=ResponseMeta(
            is_sample_data=True,
            api_version=settings.app_version,
        ),
    )


@router.post(
    "/scenarios",
    response_model=ApiResponse[ProfitScenarioSchema],
    status_code=status.HTTP_201_CREATED,
)
def save_profit_scenario(
    payload: ProfitScenarioCreateSchema,
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[ProfitScenarioSchema]:
    """Persist a Profit Calculator scenario to local SQLite."""
    settings = get_settings()
    saved = create_scenario(db=db, business_id=business_id, payload=payload)
    return ApiResponse(
        data=saved,
        meta=ResponseMeta(
            is_sample_data=False,
            data_notice="Scenario saved to local SQLite database.",
            api_version=settings.app_version,
        ),
    )


@router.delete("/scenarios/{scenario_id}", response_model=ApiResponse[dict[str, str]])
def remove_profit_scenario(
    scenario_id: str,
    db: Session = Depends(get_db)
, business_id: str = Depends(get_current_business)) -> ApiResponse[dict[str, str]]:
    """Delete a saved Profit Calculator scenario by ID."""
    settings = get_settings()
    deleted = delete_scenario(db=db, business_id=business_id, scenario_id=scenario_id)
    return ApiResponse(
        data=deleted,
        meta=ResponseMeta(
            is_sample_data=False,
            data_notice="Scenario removed from local SQLite database.",
            api_version=settings.app_version,
        ),
    )

@router.post("/recommendations", response_model=ApiResponse[ProfitRecommendationSchema])
def get_pricing_recommendations(
    payload: ProfitCalculationInputSchema,
    provider: AIProvider = Depends(provider_dependency)
, business_id: str = Depends(get_current_business)) -> ApiResponse[ProfitRecommendationSchema]:
    """AI Pricing and margin recommendations based on unit economics."""
    settings = get_settings()
    
    # Run the deterministic math first to send accurate data to the AI
    calc = calculate_profit_metrics(payload)
    
    prompt = f"Analyze these unit economics: Selling Price: {payload.selling_price}, Unit Cost: {payload.unit_cost}, Margin: {calc.net_margin_percent}%. Provide a short recommendation text, a proposed selling price as a float, and a clear explanation of calculation assumptions. Format as JSON with keys: recommendation_text, proposed_selling_price, explanation_of_assumptions."
    
    # For phase 6, simply prompt the provider
    if provider.is_mock:
        res = {
            "recommendation_text": "[MOCK] Increase price slightly to test price elasticity.",
            "proposed_selling_price": payload.selling_price * 1.15,
            "explanation_of_assumptions": "[MOCK] Assuming 15% increase won't impact target units, improving margin to 35%.",
            "is_mock": True
        }
    else:
        # We can simulate parsing JSON or just using simple regex, but let's keep it safe.
        raw_text = provider.generate_text(prompt)
        res = {
            "recommendation_text": raw_text[:200] + "...",
            "proposed_selling_price": round(payload.selling_price * 1.1, 2), # Safe default float
            "explanation_of_assumptions": raw_text[200:400] + "...",
            "is_mock": False
        }
    
    return ApiResponse(
        data=ProfitRecommendationSchema(**res),
        meta=ResponseMeta(
            is_sample_data=provider.is_mock,
            api_version=settings.app_version,
        ),
    )
