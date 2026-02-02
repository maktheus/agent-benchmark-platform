from typing import List, Optional
from uuid import UUID
from app.db.repositories.base import BaseRepository
from app.db.models.agent import AgentDB

class AgentRepository(BaseRepository[AgentDB]):
    """Repository for Agent operations"""
    
    def __init__(self, db):
        super().__init__(AgentDB, db)
    
    async def get_active(self) -> List[AgentDB]:
        """Get all active agents"""
        return await self.list_all(is_active=True)
    
    async def get_by_model(self, model_id: UUID) -> List[AgentDB]:
        """Get agents by model ID"""
        return await self.list_all(model_id=model_id)
