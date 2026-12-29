from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.schemas import AgentResponse
from app.agents.tools import AgentTools

class MarketingAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "MarketingAgent"
        
    @property
    def description(self) -> str:
        return "Generates marketing strategies, social media campaigns, and promotional offers."

    async def execute(self, task_context: Dict[str, Any]) -> AgentResponse:
        tools: AgentTools = task_context.get("tools")
        profile = tools.get_business_profile()
        products = tools.get_products()
        
        prompt = f"Create a marketing strategy for this business: {profile}. Top products: {products[:3]}. Suggest 2 social media campaigns."
        ai_response = self._call_ai(prompt)
        
        return AgentResponse(
            success=True,
            data={"marketing_strategy": ai_response}
        )
