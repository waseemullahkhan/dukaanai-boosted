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

        # Execute market research tasks
        info = tools.search_market_information(request_query)
        trends = tools.analyze_market_trends(request_query)
        competitors = tools.search_competitors(request_query)
        
        # Summarize findings
        findings = [info, trends, competitors]
        summary = tools.summarize_research_sources(findings)
        
        # Format the response
        research_data = {
            "summary": summary.get("text"),
            "sources": summary.get("sources", []),
            "evidence_classification": summary.get("evidence_classification"),
            "raw_findings": {
                "market_information": info,
                "market_trends": trends,
                "competitors": competitors
            }
        }
        
        return AgentResponse(
            success=True,
            data={"market_research": research_data}
        )
