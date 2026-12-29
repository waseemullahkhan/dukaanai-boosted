from typing import Dict, Type
from app.agents.base_agent import BaseAgent

class AgentRegistry:
    def __init__(self):
        self._agents: Dict[str, BaseAgent] = {}

    def register(self, agent: BaseAgent):
        self._agents[agent.name] = agent

    def get_agent(self, name: str) -> BaseAgent:
        if name not in self._agents:
            raise ValueError(f"Agent {name} not found in registry.")
        return self._agents[name]
        
    def list_agents(self) -> list:
        return list(self._agents.keys())

# Global registry instance
registry = AgentRegistry()
