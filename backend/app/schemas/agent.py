from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class PolicyType(str, Enum):
    """Agent policy types"""
    REACT = "react"
    PLAN_EXECUTE = "plan_execute"
    REFLECTION = "reflection"


class PolicyConfig(BaseModel):
    """Policy configuration"""
    type: PolicyType
    max_steps: int = Field(default=50, ge=1, le=100)
    max_cost: float = Field(default=10.0, ge=0)
    timeout_seconds: int = Field(default=600, ge=60, le=3600)


class AgentCreate(BaseModel):
    """Schema for creating an agent"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    model_id: str  # UUID
    system_prompt: str = Field(..., min_length=10)
    tools: List[str] = Field(default_factory=list)
    policy: PolicyConfig
    parameters: Dict[str, Any] = Field(default_factory=dict)


class AgentUpdate(BaseModel):
    """Schema for updating an agent"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    system_prompt: Optional[str] = Field(None, min_length=10)
    tools: Optional[List[str]] = None
    policy: Optional[PolicyConfig] = None
    parameters: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class AgentResponse(BaseModel):
    """Schema for agent response"""
    id: str
    name: str
    description: Optional[str]
    model_id: str
    system_prompt: str
    tools: List[str]
    policy_type: str
    policy_config: Dict[str, Any]
    parameters: Dict[str, Any]
    version: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    """Schema for list of agents"""
    agents: List[AgentResponse]
    total: int
