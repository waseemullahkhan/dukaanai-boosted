import asyncio
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.schemas import AgentResponse

class MarketResearchAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "MarketResearchAgent"
        
    @property
    def description(self) -> str:
        return "Researches market opportunities and competitor information."

    async def execute(self, task_context: Dict[str, Any]) -> AgentResponse:
        request_query = task_context.get("request_query", "general market trends")
        tools = task_context.get("tools")
        
        if not tools:
            return AgentResponse(success=False, errors=["AgentTools not provided to MarketResearchAgent."])

        # Execute consolidated market research with search grounding in worker thread
        research_result = await asyncio.to_thread(
            tools.search_market_information,
            f"Analyze market opportunities, consumer demand, competitor landscape, and trends for: {request_query}"
        )
        
        research_data = {
            "summary": research_result.get("text", ""),
            "sources": research_result.get("sources", []),
            "evidence_classification": research_result.get("evidence_classification", "AI_ANALYSIS"),
            "raw_findings": {
                "market_information": research_result.get("text", "")
            }
        }
        
        return AgentResponse(
            success=True,
            data={"market_research": research_data}
        )
