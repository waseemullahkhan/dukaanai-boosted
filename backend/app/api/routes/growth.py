from app.core.auth import get_current_business
from fastapi import APIRouter, Depends
from app.schemas.phase3 import GrowthPlanResponse
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/growth", tags=["Growth"])

@router.get("/plan", response_model=ApiResponse[GrowthPlanResponse])
def get_growth_plan(business_id: str = Depends(get_current_business)):
    """Mock AI Growth Planner."""
    return ApiResponse(
        data=GrowthPlanResponse(
            milestones=[
                "Launch Retargeting Ads on Meta (Expected lift: +12%)",
                "Introduce Product Bundles for top 3 SKUs (Expected AOV increase: +)",
                "Deploy Post-Purchase Email Flow for 'New' segment"
            ],
            current_focus="Increase Average Order Value (AOV) and Repeat Purchase Rate",
            projected_revenue_lift=25.0
        )
    )
