import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Any
import logging

from app.services.ai_provider import AIProvider
from app.agents.schemas import AgentResponse

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    def __init__(self, ai_provider: AIProvider):
        self.ai_provider = ai_provider
        
    @property
    @abstractmethod
    def name(self) -> str:
        """Agent's unique name."""
        pass
        
    @property
    @abstractmethod
    def description(self) -> str:
        """What this agent is responsible for."""
        pass

    @abstractmethod
    async def execute(self, task_context: Dict[str, Any]) -> AgentResponse:
        """Executes the agent's logic based on the task context."""
        pass

    def _call_ai(self, prompt: str) -> str:
        """Helper to invoke the LLM synchronously."""
        return self.ai_provider.generate_text(prompt)

    async def _call_ai_async(self, prompt: str) -> str:
        """Helper to invoke the LLM asynchronously in a worker thread without blocking the event loop."""
        return await asyncio.to_thread(self.ai_provider.generate_text, prompt)
