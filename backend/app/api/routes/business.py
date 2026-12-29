from app.core.auth import get_current_business
"""Business profile routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.schemas.business import BusinessProfileSchema
from app.schemas.common import ApiResponse, ResponseMeta
from app.services.business_service import get_business_profile

router = APIRouter(prefix="/business", tags=["Business"])


@router.get("/profile", response_model=ApiResponse[BusinessProfileSchema])
def read_business_profile(db: Session = Depends(get_db), business_id: str = Depends(get_current_business)) -> ApiResponse[BusinessProfileSchema]:
    """Return the merchant profile stored in local SQLite."""
    settings = get_settings()
    profile = get_business_profile(db=db, business_id=business_id)
    return ApiResponse(
        data=profile,
        meta=ResponseMeta(
            is_sample_data=profile.is_sample_profile,
            api_version=settings.app_version,
        ),
    )
