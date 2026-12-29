from app.core.auth import get_current_business
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.db_models import BusinessProfileModel, CustomerModel
from app.schemas.phase3 import CustomerSegmentResponse
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("/segments", response_model=ApiResponse[List[CustomerSegmentResponse]])
def get_customer_segments(db: Session = Depends(get_db), business_id: str = Depends(get_current_business)):
    customers = db.query(CustomerModel).filter(CustomerModel.business_id == business_id).all()
    # Dynamically assign segment based on order history to avoid overlapping/stale static columns
    for c in customers:
        if c.orders_count == 0:
            c.segment = "New"
        elif c.orders_count >= 5:
            c.segment = "VIP"
        else:
            c.segment = "At-Risk"
    return ApiResponse(data=customers)
