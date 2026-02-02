from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import uuid
import structlog

from app.db.models.agent import AgentDB
from app.db.models.model import ModelDB
from app.db.repositories.agent_repository import AgentRepository
from app.schemas.agent import AgentCreate, AgentUpdate
from app.core.agents.tools import ToolRegistry

logger = structlog.get_logger()


class AgentService:
    """Service for managing agents"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = AgentRepository(db)
    
    async def create(self, agent_data: AgentCreate) -> AgentDB:
        """Create a new agent"""
        # Validate model exists
        model_uuid = uuid.UUID(agent_data.model_id)
        result = await self.db.execute(
            select(ModelDB).where(ModelDB.id == model_uuid)
        )
        model = result.scalar_one_or_none()
        if not model:
            raise ValueError(f"Model not found: {agent_data.model_id}")
        
        # Validate tools
        available_tools = ToolRegistry.list_tools()
        for tool in agent_data.tools:
            if tool not in available_tools:
                raise ValueError(f"Unknown tool: {tool}")
        
        # Create agent
        agent = await self.repo.create({
            "id": uuid.uuid4(),
            "name": agent_data.name,
            "description": agent_data.description,
            "model_id": model_uuid,
            "system_prompt": agent_data.system_prompt,
            "tools": agent_data.tools,
            "policy_type": agent_data.policy.type.value,
            "policy_config": {
                "max_steps": agent_data.policy.max_steps,
                "max_cost": agent_data.policy.max_cost,
                "timeout_seconds": agent_data.policy.timeout_seconds
            },
            "parameters": agent_data.parameters,
            "version": "1.0",
            "is_active": True
        })
        
        await self.db.flush()
        await self.db.refresh(agent)
        
        logger.info("agent_created", agent_id=str(agent.id), name=agent.name)
        return agent
    
    async def get(self, agent_id: uuid.UUID) -> Optional[AgentDB]:
        """Get agent by ID"""
        return await self.repo.get(agent_id)
    
    async def list_all(self, active_only: bool = False) -> List[AgentDB]:
        """List all agents"""
        if active_only:
            return await self.repo.get_active()
        return await self.repo.list_all()
    
    async def update(self, agent_id: uuid.UUID, agent_data: AgentUpdate) -> Optional[AgentDB]:
        """Update agent"""
        agent = await self.get(agent_id)
        if not agent:
            return None
        
        update_data = {}
        if agent_data.name is not None:
            update_data["name"] = agent_data.name
        if agent_data.description is not None:
            update_data["description"] = agent_data.description
        if agent_data.system_prompt is not None:
            update_data["system_prompt"] = agent_data.system_prompt
        if agent_data.tools is not None:
            # Validate tools
            available_tools = ToolRegistry.list_tools()
            for tool in agent_data.tools:
                if tool not in available_tools:
                    raise ValueError(f"Unknown tool: {tool}")
            update_data["tools"] = agent_data.tools
        if agent_data.policy is not None:
            update_data["policy_type"] = agent_data.policy.type.value
            update_data["policy_config"] = {
                "max_steps": agent_data.policy.max_steps,
                "max_cost": agent_data.policy.max_cost,
                "timeout_seconds": agent_data.policy.timeout_seconds
            }
        if agent_data.parameters is not None:
            update_data["parameters"] = agent_data.parameters
        if agent_data.is_active is not None:
            update_data["is_active"] = agent_data.is_active
        
        updated_agent = await self.repo.update(agent_id, update_data)
        if updated_agent:
            await self.db.flush()
        
        logger.info("agent_updated", agent_id=str(agent_id))
        return updated_agent
        
        logger.info("agent_updated", agent_id=str(agent.id))
        return agent
    
    async def delete(self, agent_id: uuid.UUID) -> bool:
        """Delete agent"""
        success = await self.repo.delete(agent_id)
        if success:
            await self.db.flush()
        
        logger.info("agent_deleted", agent_id=str(agent_id))
        return success
