from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.agents.schemas import AgentResponse
from app.agents.tools import AgentTools

class AnalyticsAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "AnalyticsAgent"
        
    @property
    def description(self) -> str:
        return "Calculates profits, identifies top products, and generates data-driven recommendations."

    async def execute(self, task_context: Dict[str, Any]) -> AgentResponse:
        tools: AgentTools = task_context.get("tools")
        sales_summary = tools.get_sales_summary()
        
        # We can simulate picking the best product and calculating profit
        products = tools.get_products()
        if products:
            best_product = products[0]
            profit_data = tools.calculate_profit(best_product['price'], best_product['unit_cost'])
        else:
            profit_data = {"error": "No products available to calculate"}

        prompt = f"Analyze these metrics and provide 3 data-driven recommendations. Sales: {sales_summary}, Example Profit: {profit_data}"
        ai_response = self._call_ai(prompt)
        
        return AgentResponse(
            success=True,
            data={
                "profitability_analysis": ai_response,
                "metrics": sales_summary,
                "sample_profit": profit_data
            }
        )
