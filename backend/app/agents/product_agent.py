import json
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.schemas import AgentResponse
from app.agents.tools import AgentTools

class ProductAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "ProductAgent"
        
    @property
    def description(self) -> str:
        return "Analyzes products, suggests SEO titles/keywords, and identifies strengths/weaknesses."

    async def execute(self, task_context: Dict[str, Any]) -> AgentResponse:
        tools: AgentTools = task_context.get("tools")
        products = tools.get_products()
        
        prompt = f"Analyze the following products and provide a brief summary of strengths, weaknesses, and SEO suggestions. Products: {products}"
        ai_response = await self._call_ai_async(prompt)
        
        return AgentResponse(
            success=True,
            data={"product_analysis": ai_response, "products_count": len(products)}
        )
