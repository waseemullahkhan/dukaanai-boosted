"""Schemas for authentication and memberships."""

from datetime import datetime
from pydantic import BaseModel, ConfigDict
from app.schemas.business import BusinessProfileSchema

class UserBusinessMembershipSchema(BaseModel):
    id: str
    firebase_uid: str
    business_id: str
    role: str
    status: str
    joined_at: datetime
    business: BusinessProfileSchema
    
    model_config = ConfigDict(from_attributes=True)