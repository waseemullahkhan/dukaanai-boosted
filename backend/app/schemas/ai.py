from pydantic import BaseModel
from typing import Optional, List

class AIStatusResponse(BaseModel):
    provider: str
    vertex_configured: bool
    mock_fallback_allowed: bool

class ProductDescriptionRequest(BaseModel):
    name: str
    category: str
    features: Optional[List[str]] = []
    tone: str = "professional"

class ProductDescriptionResponse(BaseModel):
    generated_description: str
    is_mock: bool

class SEORequest(BaseModel):
    product_name: str
    description: str

class SEOResponse(BaseModel):
    seo_title: str
    seo_description: str
    keywords: List[str]
    presentation_improvements: List[str]
    is_mock: bool

class MarketingContentRequest(BaseModel):
    product_id: str
    platform: str
    tone: str = "professional"

class MarketingContentResponse(BaseModel):
    generated_copy: str
    headlines: List[str]
    campaign_ideas: List[str]
    hashtags: List[str]
    is_mock: bool

class GrowthAdviceRequest(BaseModel):
    business_context: str
    question: str

class GrowthAdviceResponse(BaseModel):
    advice: str
    strategies: List[str]
    is_mock: bool

class MarketResearchRequest(BaseModel):
    query: str

class MarketResearchResponse(BaseModel):
    summary: str
    sources: List[dict]
    evidence_classification: str
    raw_findings: dict
    is_mock: bool
