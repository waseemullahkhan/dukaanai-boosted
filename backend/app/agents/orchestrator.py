import asyncio
import logging
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.db_models import AgentTaskModel
from app.agents.agent_registry import registry
from app.agents.tools import AgentTools
from app.agents.schemas import TaskState, TaskPlan, GrowthReport
from app.services.ai_provider import AIProvider

logger = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self, db: Session, ai_provider: AIProvider, business_id: str):
        self.db = db
        self.ai_provider = ai_provider
        self.business_id = business_id
        self.tools = AgentTools(db, self.business_id, ai_provider)

    async def run_task(self, task_id: str):
        db = SessionLocal()
        try:
            tools = AgentTools(db, self.business_id, self.ai_provider)
            task_model = db.query(AgentTaskModel).filter(
                AgentTaskModel.id == task_id,
                AgentTaskModel.business_id == self.business_id
            ).first()
            if not task_model:
                logger.error(f"Task {task_id} not found.")
                return

            task_model.status = "planning"
            db.commit()

            try:
                manager = registry.get_agent("ManagerAgent")
                manager.ai_provider = self.ai_provider
                
                context = {
                    "request_query": task_model.request_query,
                    "available_agents": registry.list_agents(),
                    "tools": tools
                }
                
                # Step 1: Planning
                plan_response = await manager.execute(context)
                if not plan_response.success:
                    raise Exception("Manager failed to create a plan.")
                    
                task_model.plan = plan_response.data["plan"]
                task_model.status = "running"
                db.commit()

                plan = TaskPlan(**task_model.plan)
                
                # Step 2: Execution (Parallel execution based on dependencies with concurrency control)
                results = {}
                tasks = {}
                sem = asyncio.Semaphore(2)
                
                async def run_agent(agent_name: str):
                    deps = plan.dependencies.get(agent_name, [])
                    if deps:
                        await asyncio.gather(*(tasks[dep] for dep in deps if dep in tasks))
                    
                    async with sem:
                        agent = registry.get_agent(agent_name)
                        agent.ai_provider = self.ai_provider
                        
                        agent_context = {
                            "request_query": task_model.request_query,
                            "tools": tools,
                            "previous_results": {d: results.get(d) for d in deps}
                        }
                        
                        res = await agent.execute(agent_context)
                        if res.success:
                            results[agent_name] = res.data
                        else:
                            results[agent_name] = {"error": res.errors}

                for agent_name in plan.agents_required:
                    if agent_name == "ManagerAgent": continue
                    tasks[agent_name] = asyncio.create_task(run_agent(agent_name))
                    
                if tasks:
                    await asyncio.gather(*tasks.values())
                
                # Step 3: Aggregation
                final_report_markdown = manager.aggregate_results(results)
                
                # Save results
                task_model.results = {
                    "agent_results": results,
                    "final_report": final_report_markdown
                }
                task_model.status = "completed"
                db.commit()

            except Exception as e:
                logger.error(f"Task {task_id} failed: {str(e)}")
                task_model.status = "failed"
                task_model.errors = [str(e)]
                db.commit()
        finally:
            db.close()
