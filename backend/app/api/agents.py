from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from app.db.session import get_db
from app.schemas.agent import (
    AgentCreate,
    AgentUpdate,
    AgentResponse,
    AgentListResponse
)
from app.services.agent_service import AgentService
from app.core.agents.tools import ToolRegistry

router = APIRouter()


def get_agent_service(db: AsyncSession = Depends(get_db)) -> AgentService:
    """Dependency for agent service"""
    return AgentService(db)


@router.get("/tools")
async def list_available_tools():
    """List available tools"""
    tools = ToolRegistry.list_tools()
    tool_instances = ToolRegistry.get_tools(tools)
    
    return {
        "tools": [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": [
                    {
                        "name": p.name,
                        "type": p.type,
                        "description": p.description,
                        "required": p.required
                    }
                    for p in tool.parameters
                ]
            }
            for tool in tool_instances
        ]
    }


@router.post("/agents", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreate,
    service: AgentService = Depends(get_agent_service)
):
    """Create a new agent"""
    try:
        agent = await service.create(agent_data)
        return AgentResponse(
            id=str(agent.id),
            name=agent.name,
            description=agent.description,
            model_id=str(agent.model_id),
            system_prompt=agent.system_prompt,
            tools=agent.tools,
            policy_type=agent.policy_type,
            policy_config=agent.policy_config,
            parameters=agent.parameters,
            version=agent.version,
            is_active=agent.is_active,
            created_at=agent.created_at,
            updated_at=agent.updated_at
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/agents", response_model=AgentListResponse)
async def list_agents(
    active_only: bool = False,
    service: AgentService = Depends(get_agent_service)
):
    """List all agents"""
    agents = await service.list_all(active_only=active_only)
    
    return AgentListResponse(
        agents=[
            AgentResponse(
                id=str(a.id),
                name=a.name,
                description=a.description,
                model_id=str(a.model_id),
                system_prompt=a.system_prompt,
                tools=a.tools,
                policy_type=a.policy_type,
                policy_config=a.policy_config,
                parameters=a.parameters,
                version=a.version,
                is_active=a.is_active,
                created_at=a.created_at,
                updated_at=a.updated_at
            )
            for a in agents
        ],
        total=len(agents)
    )


@router.get("/agents/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: str,
    service: AgentService = Depends(get_agent_service)
):
    """Get agent by ID"""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid agent ID")
    
    agent = await service.get(agent_uuid)
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    
    return AgentResponse(
        id=str(agent.id),
        name=agent.name,
        description=agent.description,
        model_id=str(agent.model_id),
        system_prompt=agent.system_prompt,
        tools=agent.tools,
        policy_type=agent.policy_type,
        policy_config=agent.policy_config,
        parameters=agent.parameters,
        version=agent.version,
        is_active=agent.is_active,
        created_at=agent.created_at,
        updated_at=agent.updated_at
    )


@router.put("/agents/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    agent_data: AgentUpdate,
    service: AgentService = Depends(get_agent_service)
):
    """Update agent"""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid agent ID")
    
    try:
        agent = await service.update(agent_uuid, agent_data)
        if not agent:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
        
        return AgentResponse(
            id=str(agent.id),
            name=agent.name,
            description=agent.description,
            model_id=str(agent.model_id),
            system_prompt=agent.system_prompt,
            tools=agent.tools,
            policy_type=agent.policy_type,
            policy_config=agent.policy_config,
            parameters=agent.parameters,
            version=agent.version,
            is_active=agent.is_active,
            created_at=agent.created_at,
            updated_at=agent.updated_at
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/agents/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: str,
    service: AgentService = Depends(get_agent_service)
):
    """Delete agent"""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid agent ID")
    
    success = await service.delete(agent_uuid)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
