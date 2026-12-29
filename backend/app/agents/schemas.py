from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AgentResponse(BaseModel):
    success: bool
    data: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)

class TaskPlan(BaseModel):
    steps: List[str]
    agents_required: List[str]
    dependencies: Dict[str, List[str]] = Field(default_factory=dict)

class TaskState(BaseModel):
    id: str
    request_query: str
    status: str
    plan: Optional[TaskPlan] = None
    results: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)

class GrowthReport(BaseModel):
    business_overview: str = ""
    product_analysis: str = ""
    market_research: str = ""
    marketing_strategy: str = ""
    profitability_analysis: str = ""
    customer_engagement_strategy: str = ""
    prioritized_recommendations: List[str] = Field(default_factory=list)
    sources_and_limitations: str = ""
