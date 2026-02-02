from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import uuid
import asyncio
import json

from app.db.session import get_db
from app.schemas.run import (
    RunCreate,
    RunResponse,
    RunListResponse,
    TaskExecutionResponse,
    ExecutionStepResponse
)
from app.services.run_service import RunService

router = APIRouter()


def get_run_service(db: AsyncSession = Depends(get_db)) -> RunService:
    """Dependency for run service"""
    return RunService(db)


@router.post("/runs", response_model=RunResponse, status_code=status.HTTP_201_CREATED)
async def create_run(
    run_data: RunCreate,
    service: RunService = Depends(get_run_service)
):
    """Create a new benchmark run"""
    try:
        run = await service.create(run_data)
        return RunResponse(
            id=str(run.id),
            agent_id=str(run.agent_id),
            dataset=run.dataset,
            dataset_version=run.dataset_version,
            status=run.status,
            total_tasks=run.total_tasks,
            completed_tasks=run.completed_tasks,
            passed_tasks=run.passed_tasks,
            failed_tasks=run.failed_tasks,
            error_tasks=run.error_tasks,
            total_cost=run.total_cost,
            avg_duration=run.avg_duration,
            started_at=run.started_at,
            completed_at=run.completed_at,
            created_at=run.created_at
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/runs", response_model=RunListResponse)
async def list_runs(
    agent_id: Optional[str] = None,
    service: RunService = Depends(get_run_service)
):
    """List all runs"""
    runs = await service.list_all(agent_id=agent_id)
    
    return RunListResponse(
        runs=[
            RunResponse(
                id=str(r.id),
                agent_id=str(r.agent_id),
                dataset=r.dataset,
                dataset_version=r.dataset_version,
                status=r.status,
                total_tasks=r.total_tasks,
                completed_tasks=r.completed_tasks,
                passed_tasks=r.passed_tasks,
                failed_tasks=r.failed_tasks,
                error_tasks=r.error_tasks,
                total_cost=r.total_cost,
                avg_duration=r.avg_duration,
                started_at=r.started_at,
                completed_at=r.completed_at,
                created_at=r.created_at
            )
            for r in runs
        ],
        total=len(runs)
    )


@router.get("/runs/{run_id}", response_model=RunResponse)
async def get_run(
    run_id: str,
    service: RunService = Depends(get_run_service)
):
    """Get run by ID"""
    try:
        run_uuid = uuid.UUID(run_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid run ID")
    
    run = await service.get(run_uuid)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    
    return RunResponse(
        id=str(run.id),
        agent_id=str(run.agent_id),
        dataset=run.dataset,
        dataset_version=run.dataset_version,
        status=run.status,
        total_tasks=run.total_tasks,
        completed_tasks=run.completed_tasks,
        passed_tasks=run.passed_tasks,
        failed_tasks=run.failed_tasks,
        error_tasks=run.error_tasks,
        total_cost=run.total_cost,
        avg_duration=run.avg_duration,
        started_at=run.started_at,
        completed_at=run.completed_at,
        created_at=run.created_at
    )


@router.get("/runs/{run_id}/executions", response_model=List[TaskExecutionResponse])
async def list_run_executions(
    run_id: str,
    service: RunService = Depends(get_run_service)
):
    """List all task executions for a run"""
    try:
        run_uuid = uuid.UUID(run_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid run ID")
    
    executions = await service.get_executions(run_uuid)
    
    return [
        TaskExecutionResponse(
            id=str(e.id),
            run_id=str(e.run_id),
            task_id=e.task_id,
            status=e.status,
            patch=e.patch,
            test_results=e.test_results,
            cost=e.cost,
            duration=e.duration,
            steps_count=e.steps_count,
            error_message=e.error_message,
            started_at=e.started_at,
            completed_at=e.completed_at,
            created_at=e.created_at
        )
        for e in executions
    ]


@router.get("/executions/{execution_id}", response_model=TaskExecutionResponse)
async def get_execution(
    execution_id: str,
    service: RunService = Depends(get_run_service)
):
    """Get specific task execution"""
    try:
        exec_uuid = uuid.UUID(execution_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid execution ID")
    
    execution = await service.get_execution(exec_uuid)
    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Execution not found")
    
    return TaskExecutionResponse(
        id=str(execution.id),
        run_id=str(execution.run_id),
        task_id=execution.task_id,
        status=execution.status,
        patch=execution.patch,
        test_results=execution.test_results,
        cost=execution.cost,
        duration=execution.duration,
        steps_count=execution.steps_count,
        error_message=execution.error_message,
        started_at=execution.started_at,
        completed_at=execution.completed_at,
        created_at=execution.created_at
    )


@router.get("/executions/{execution_id}/steps", response_model=List[ExecutionStepResponse])
async def get_execution_steps(
    execution_id: str,
    service: RunService = Depends(get_run_service)
):
    """Get all steps for an execution"""
    try:
        exec_uuid = uuid.UUID(execution_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid execution ID")
    
    steps = await service.get_execution_steps(exec_uuid)
    
    return [
        ExecutionStepResponse(
            id=str(s.id),
            execution_id=str(s.execution_id),
            step_number=s.step_number,
            step_type=s.step_type,
            action=s.action,
            input_data=s.input_data,
            output_data=s.output_data,
            created_at=s.created_at
        )
        for s in steps
    ]


@router.websocket("/ws/runs/{run_id}")
async def run_progress_websocket(websocket: WebSocket, run_id: str):
    """WebSocket for real-time run progress updates"""
    await websocket.accept()
    
    try:
        # Poll database for updates
        async with AsyncSession() as db:
            service = RunService(db)
            
            while True:
                try:
                    run_uuid = uuid.UUID(run_id)
                    run = await service.get(run_uuid)
                    
                    if run:
                        await websocket.send_json({
                            "run_id": str(run.id),
                            "status": run.status,
                            "completed": run.completed_tasks,
                            "total": run.total_tasks,
                            "passed": run.passed_tasks,
                            "failed": run.failed_tasks,
                            "errors": run.error_tasks,
                            "cost": run.total_cost,
                            "pass_rate": run.passed_tasks / run.completed_tasks if run.completed_tasks > 0 else 0
                        })
                    
                    # Check if run is complete
                    if run and run.status in ["completed", "failed"]:
                        break
                    
                    await asyncio.sleep(2)  # Poll every 2 seconds
                    
                except Exception as e:
                    await websocket.send_json({"error": str(e)})
                    break
                    
    except WebSocketDisconnect:
        pass
