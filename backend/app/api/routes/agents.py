from app.core.auth import get_current_business
import uuid
import json
import asyncio
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import limiter
from app.models.db_models import BusinessProfileModel, AgentTaskModel
from app.schemas.common import ApiResponse
from app.services.ai_provider import get_ai_provider, AIProvider
from app.agents.schemas import TaskState
from app.agents.orchestrator import Orchestrator

router = APIRouter(prefix="/agents", tags=["Multi-Agent Orchestration"])

def provider_dependency(business_id: str = Depends(get_current_business)) -> AIProvider:
    return get_ai_provider()

@router.post("/task", response_model=ApiResponse[TaskState])
@limiter.limit("10/minute")
async def create_task(
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    provider: AIProvider = Depends(provider_dependency)
, business_id: str = Depends(get_current_business)):
    body = await request.json()
    query = body.get("query", "")
    if not query:
        raise HTTPException(status_code=400, detail="Query is required.")

    task_id = str(uuid.uuid4())
    task_model = AgentTaskModel(
        id=task_id,
        business_id=business_id,
        request_query=query,
        status="pending"
    )
    db.add(task_model)
    db.commit()
    db.refresh(task_model)

    # Fire background task
    orchestrator = Orchestrator(db=db, ai_provider=provider, business_id=business_id)
    background_tasks.add_task(orchestrator.run_task, task_id)

    task_state = TaskState(
        id=task_model.id,
        request_query=task_model.request_query,
        status=task_model.status,
    )

    return ApiResponse(data=task_state)

@router.get("/task/{task_id}", response_model=ApiResponse[TaskState])
@limiter.limit("100/minute")
def get_task(request: Request, task_id: str, db: Session = Depends(get_db), business_id: str = Depends(get_current_business)):
    task_model = db.query(AgentTaskModel).filter(
        AgentTaskModel.id == task_id,
        AgentTaskModel.business_id == business_id
    ).first()
    if not task_model:
        raise HTTPException(status_code=404, detail="Task not found.")

    task_state = TaskState(
        id=task_model.id,
        request_query=task_model.request_query,
        status=task_model.status,
        plan=task_model.plan,
        results=task_model.results or {},
        errors=task_model.errors or []
    )
    return ApiResponse(data=task_state)

@router.get("/task/{task_id}/stream")
@limiter.limit("100/minute")
async def stream_task(request: Request, task_id: str, db: Session = Depends(get_db), business_id: str = Depends(get_current_business)):
    """SSE endpoint for real-time task updates."""
    async def event_generator():
        last_status = None
        try:
            while True:
                if await request.is_disconnected():
                    break
                    
                # Re-fetch task and clear transaction cache
                db.commit()
                task_model = db.query(AgentTaskModel).filter(
                    AgentTaskModel.id == task_id,
                    AgentTaskModel.business_id == business_id
                ).first()
                if not task_model:
                    yield f"data: {json.dumps({'error': 'Task not found'})}\n\n"
                    break

                current_status = task_model.status
                if current_status != last_status:
                    data = {
                        "id": task_model.id,
                        "status": current_status,
                        "results": task_model.results,
                        "errors": task_model.errors
                    }
                    yield f"data: {json.dumps(data)}\n\n"
                    last_status = current_status

                if current_status in ["completed", "failed", "cancelled"]:
                    break
                    
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
