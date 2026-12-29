from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class MarketingCopyRequest(BaseModel):
    product_id: str
    tone: str = "professional"
    platform: str = "instagram"

class MarketingCopyResponse(BaseModel):
    generated_copy: str
    hashtags: List[str]
    suggested_imagery: str

class CampaignBase(BaseModel):
    name: str
    status: str
    platform: str
    budget: float
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class CampaignCreate(CampaignBase):
    pass

class CampaignResponse(CampaignBase):
    id: str
    spend: float
    revenue: float
    roas: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class CustomerSegmentResponse(BaseModel):
    id: str
    name: str
    email: str
    segment: str
    total_spent: float
    orders_count: int
    last_order_date: Optional[datetime]

    class Config:
        from_attributes = True

class GrowthPlanResponse(BaseModel):
    milestones: List[str]
    current_focus: str
    projected_revenue_lift: float
