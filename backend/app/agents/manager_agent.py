import json
from typing import Dict, Any, List
from app.agents.base_agent import BaseAgent
from app.agents.schemas import AgentResponse, TaskPlan

class ManagerAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "ManagerAgent"
        
    @property
    def description(self) -> str:
        return "Understands the request, creates an execution plan, and coordinates specialist agents."

    async def execute(self, task_context: Dict[str, Any]) -> AgentResponse:
        request_query = task_context.get("request_query", "")
        available_agents = task_context.get("available_agents", [])
        
        # In a real setup, we'd prompt the LLM to output a structured JSON plan.
        # For this phase, we'll build a static generic plan if the LLM output parsing is risky, 
        # or we'll ask the LLM to return JSON. Since Gemini supports JSON mode (if requested), we can try it.
        # We will use a safe deterministic plan for now to guarantee execution graph stability.
        
        plan = TaskPlan(
            steps=["Product Analysis", "Market Research", "Analytics", "Marketing", "Customer Engagement"],
            agents_required=["ProductAgent", "MarketResearchAgent", "AnalyticsAgent", "MarketingAgent", "CustomerEngagementAgent"],
            dependencies={
                "MarketingAgent": ["ProductAgent", "MarketResearchAgent"],
                "CustomerEngagementAgent": ["AnalyticsAgent"]
            }
        )
        
        return AgentResponse(
            success=True,
            data={"plan": plan.model_dump()}
        )

    def aggregate_results(self, agent_results: Dict[str, Any]) -> str:
        prompt = f"Summarize the following agent results into a cohesive final Growth Report:\n{json.dumps(agent_results)}\nOutput the report in markdown."
        return self._call_ai(prompt)
