from app.core.auth import get_current_business
from fastapi import APIRouter, Depends
from app.schemas.phase3 import MarketingCopyRequest, MarketingCopyResponse
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/marketing", tags=["Marketing"])

@router.post("/generate", response_model=ApiResponse[MarketingCopyResponse])
def generate_marketing_copy(request: MarketingCopyRequest, business_id: str = Depends(get_current_business)):
    """Mock AI generation for marketing copy."""
    # Mock response to keep it local
    platform_name = request.platform.capitalize()
    mock_copy = f"?? Elevate your {platform_name} presence with our latest drop! Don't miss out on the ultimate glow-up. Shop now via the link in our bio! ?"
    
    return ApiResponse(
        data=MarketingCopyResponse(
            generated_copy=mock_copy,
            hashtags=["#DukaanBoost", "#Growth", f"#{platform_name}Style"],
            suggested_imagery="A brightly lit, aesthetic flat-lay photo of the product with minimal props."
        )
    )
