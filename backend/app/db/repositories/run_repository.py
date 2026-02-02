from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from app.db.repositories.base import BaseRepository
from app.db.models.agent import RunDB, TaskExecutionDB, ExecutionStepDB

class RunRepository(BaseRepository[RunDB]):
    """Repository for Run operations"""
    
    def __init__(self, db):
        super().__init__(RunDB, db)
    
    async def get_executions(self, run_id: UUID) -> List[TaskExecutionDB]:
        """Get all executions for a run"""
        result = await self.db.execute(
            select(TaskExecutionDB).where(TaskExecutionDB.run_id == run_id)
        )
        return list(result.scalars().all())
    
    async def get_execution(self, exec_id: UUID) -> Optional[TaskExecutionDB]:
        """Get specific task execution"""
        result = await self.db.execute(
            select(TaskExecutionDB).where(TaskExecutionDB.id == exec_id)
        )
        return result.scalar_one_or_none()
        
    async def get_execution_steps(self, exec_id: UUID) -> List[ExecutionStepDB]:
        """Get all steps for an execution"""
        result = await self.db.execute(
            select(ExecutionStepDB)
            .where(ExecutionStepDB.execution_id == exec_id)
            .order_by(ExecutionStepDB.step_number)
        )
        return list(result.scalars().all())
