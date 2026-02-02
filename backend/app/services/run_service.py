from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import uuid
import structlog

from app.db.models.agent import RunDB, AgentDB, TaskExecutionDB, ExecutionStepDB
from app.db.repositories.run_repository import RunRepository
from app.schemas.run import RunCreate
from app.core.runner.swebench import SWEBenchDataset
from app.worker.tasks import start_run

logger = structlog.get_logger()


class RunService:
    """Service for managing benchmark runs"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = RunRepository(db)
    
    async def create(self, run_data: RunCreate) -> RunDB:
        """Create a new run"""
        # Validate agent exists
        agent_uuid = uuid.UUID(run_data.agent_id)
        result = await self.db.execute(
            select(AgentDB).where(AgentDB.id == agent_uuid)
        )
        agent = result.scalar_one_or_none()
        if not agent:
            raise ValueError(f"Agent not found: {run_data.agent_id}")
        
        # Load dataset
        dataset = SWEBenchDataset()
        tasks = dataset.load_dataset(run_data.dataset)
        
        # Filter tasks if specific IDs provided
        if run_data.task_ids:
            tasks = [t for t in tasks if t["task_id"] in run_data.task_ids]
        
        if not tasks:
            raise ValueError("No tasks found for this dataset/filter")
        
        # Create run
        run = await self.repo.create({
            "id": uuid.uuid4(),
            "agent_id": agent_uuid,
            "dataset": run_data.dataset,
            "dataset_version": run_data.dataset_version,
            "status": "pending",
            "total_tasks": len(tasks),
            "completed_tasks": 0,
            "passed_tasks": 0,
            "failed_tasks": 0,
            "error_tasks": 0,
            "total_cost": 0.0
        })
        
        await self.db.flush()
        await self.db.refresh(run)

        # Commit transaction ensuring Run is visible to potential background workers
        await self.db.commit()
        
        # Dispatch Celery task
        task_ids = [t["task_id"] for t in tasks]
        start_run.delay(str(run.id), str(agent.id), task_ids)
        
        logger.info("run_created", run_id=str(run.id), total_tasks=len(tasks))
        return run
    
    async def get(self, run_id: uuid.UUID) -> Optional[RunDB]:
        """Get run by ID"""
        return await self.repo.get(run_id)
    
    async def list_all(self, agent_id: Optional[str] = None) -> List[RunDB]:
        """List all runs"""
        filters = {}
        if agent_id:
            filters["agent_id"] = uuid.UUID(agent_id)
            
        return await self.repo.list_all(**filters)
    
    async def get_executions(self, run_id: uuid.UUID) -> List[TaskExecutionDB]:
        """Get all task executions for a run"""
        return await self.repo.get_executions(run_id)
    
    async def get_execution(self, execution_id: uuid.UUID) -> Optional[TaskExecutionDB]:
        """Get specific task execution"""
        return await self.repo.get_execution(execution_id)
    
    async def get_execution_steps(self, execution_id: uuid.UUID) -> List[ExecutionStepDB]:
        """Get all steps for an execution"""
        return await self.repo.get_execution_steps(execution_id)
