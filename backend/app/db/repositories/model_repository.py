from typing import List, Optional
from uuid import UUID
from sqlalchemy import select
from app.db.repositories.base import BaseRepository
from app.db.models.model import ModelDB

class ModelRepository(BaseRepository[ModelDB]):
    """Repository for Model operations"""
    
    def __init__(self, db):
        super().__init__(ModelDB, db)
    
    async def get_active(self) -> List[ModelDB]:
        """Get all active models"""
        return await self.list_all(is_active=True)
    
    async def get_by_provider(self, provider: str) -> List[ModelDB]:
        """Get models by provider"""
        return await self.list_all(provider=provider)
