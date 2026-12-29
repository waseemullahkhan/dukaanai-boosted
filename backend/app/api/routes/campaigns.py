from app.core.auth import get_current_business
from sqlalchemy import select
from fastapi import APIRouter, Depends, Request
from app.core.rate_limit import limiter
from sqlalchemy.orm import Session
from typing import List
from uuid import uuid4

from app.core.database import get_db
from app.models.db_models import BusinessProfileModel, CampaignModel
from app.schemas.phase3 import CampaignResponse, CampaignCreate
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])

@router.get("", response_model=ApiResponse[List[CampaignResponse]])
def list_campaigns(db: Session = Depends(get_db), business_id: str = Depends(get_current_business)):
    campaigns = db.query(CampaignModel).filter(CampaignModel.business_id == business_id).all()
    return ApiResponse(data=campaigns)

@router.post("", response_model=ApiResponse[CampaignResponse])
@limiter.limit("30/minute")
def create_campaign(request: Request, req: CampaignCreate, db: Session = Depends(get_db), business_id: str = Depends(get_current_business)):
    db_obj = CampaignModel(
        business_id=business_id,
        id=str(uuid4()),
        name=req.name,
        status=req.status,
        platform=req.platform,
        budget=req.budget,
        start_date=req.start_date,
        end_date=req.end_date
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return ApiResponse(data=db_obj)
