from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.schemas import AgentResponse
from app.agents.tools import AgentTools

class CustomerEngagementAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "CustomerEngagementAgent"
        
    @property
    def description(self) -> str:
        return "Recommends retention strategies and generates personalized message templates."

    async def execute(self, task_context: Dict[str, Any]) -> AgentResponse:
        tools: AgentTools = task_context.get("tools")
        segments = tools.get_customer_segments()
        
        prompt = f"Generate a customer engagement strategy and 1 WhatsApp template for each of these segments: {segments}. Do not send actual messages."
        ai_response = self._call_ai(prompt)
        
        return AgentResponse(
            success=True,
            data={"customer_engagement_strategy": ai_response}
        )
