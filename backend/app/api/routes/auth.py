"""Authentication and membership routes."""

from fastapi import APIRouter, Depends, Request
from app.core.rate_limit import limiter
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.auth import FirebaseUser, get_current_user
from app.core.database import get_db
from app.models.db_models import UserBusinessMembershipModel, BusinessProfileModel
from app.schemas.common import ApiResponse, ResponseMeta
from app.schemas.auth import UserBusinessMembershipSchema
from app.core.config import get_settings

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.get("/memberships", response_model=ApiResponse[list[UserBusinessMembershipSchema]])
@limiter.limit("5/minute")
def list_memberships(
    request: Request,
    user: FirebaseUser = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Return the authenticated user's active business memberships."""
    results = db.execute(
        select(UserBusinessMembershipModel, BusinessProfileModel)
        .join(BusinessProfileModel, UserBusinessMembershipModel.business_id == BusinessProfileModel.business_id)
        .where(
            UserBusinessMembershipModel.firebase_uid == user.uid,
            UserBusinessMembershipModel.status == "active"
        )
    ).all()
    
    import json
    response_data = []
    is_sample = True
    for membership, profile in results:
        try:
            goals = json.loads(profile.goals_json) if profile.goals_json else []
        except:
            goals = []
            
        m_dict = {
            "id": membership.id,
            "firebase_uid": membership.firebase_uid,
            "business_id": membership.business_id,
            "role": membership.role,
            "status": membership.status,
            "joined_at": membership.created_at,
            "business": {
                "merchant_name": profile.merchant_name,
                "owner_initials": profile.owner_initials,
                "business_name": profile.business_name,
                "tagline": profile.tagline,
                "industry": profile.industry,
                "business_type": profile.business_type,
                "location": profile.location,
                "email": profile.email,
                "currency": profile.currency,
                "currency_symbol": profile.currency_symbol,
                "timezone": profile.timezone,
                "plan_label": profile.plan_label,
                "store_status": profile.store_status,
                "onboarding_phase": profile.onboarding_phase,
                "goals": goals,
                "connected_integrations": [],
                "is_sample_profile": profile.is_sample_profile,
            }
        }
        response_data.append(m_dict)
        if not profile.is_sample_profile:
            is_sample = False
            
    settings = get_settings()
    
    return ApiResponse(
        data=response_data,
        meta=ResponseMeta(
            is_sample_data=is_sample,
            api_version=settings.app_version
        )
    )
