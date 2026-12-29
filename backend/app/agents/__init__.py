from app.agents.agent_registry import registry
from app.agents.manager_agent import ManagerAgent
from app.agents.product_agent import ProductAgent
from app.agents.marketing_agent import MarketingAgent
from app.agents.market_research_agent import MarketResearchAgent
from app.agents.analytics_agent import AnalyticsAgent
from app.agents.customer_engagement_agent import CustomerEngagementAgent

# Register all agents
registry.register(ManagerAgent(ai_provider=None)) # Provider set dynamically per request
registry.register(ProductAgent(ai_provider=None))
registry.register(MarketingAgent(ai_provider=None))
registry.register(MarketResearchAgent(ai_provider=None))
registry.register(AnalyticsAgent(ai_provider=None))
registry.register(CustomerEngagementAgent(ai_provider=None))
