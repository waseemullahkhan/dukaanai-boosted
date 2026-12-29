import pytest
import anyio
from app.agents.agent_registry import registry
from app.services.ai_provider import MockAIProvider
from app.agents.schemas import TaskPlan
from app.agents.tools import AgentTools

class MockTools:
    def get_products(self):
        return [{"id": "1", "name": "Mug", "price": 10.0, "unit_cost": 5.0}]
    def get_business_profile(self):
        return {"name": "Test Store", "industry": "Retail"}
    def get_sales_summary(self):
        return {"monthly_revenue": 100}
    def calculate_profit(self, *args, **kwargs):
        return {"net_profit": 5}
    def get_customer_segments(self):
        return [{"name": "VIP", "count": 10}]

@pytest.fixture
def agent_tools():
    return MockTools()

@pytest.fixture
def mock_provider():
    return MockAIProvider()

def test_manager_planning(mock_provider, agent_tools):
    manager = registry.get_agent("ManagerAgent")
    manager.ai_provider = mock_provider
    
    context = {
        "request_query": "Test query",
        "available_agents": registry.list_agents(),
        "tools": agent_tools
    }
    
    async def run():
        return await manager.execute(context)
    
    response = anyio.run(run)
    assert response.success is True
    
    plan = TaskPlan(**response.data["plan"])
    assert "ProductAgent" in plan.agents_required
    assert "MarketingAgent" in plan.agents_required
    
def test_product_agent(mock_provider, agent_tools):
    agent = registry.get_agent("ProductAgent")
    agent.ai_provider = mock_provider
    
    context = {"tools": agent_tools}
    
    async def run():
        return await agent.execute(context)
        
    response = anyio.run(run)
    
    assert response.success is True
    assert "product_analysis" in response.data
    assert "MOCK" in response.data["product_analysis"]
