from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class RunCreate(BaseModel):
    """Schema for creating a run"""
    agent_id: str  # UUID
    dataset: str = Field(..., description="Dataset name (swe-bench-lite, swe-bench-verified, etc.)")
    dataset_version: Optional[str] = None
    task_ids: Optional[List[str]] = Field(None, description="Specific task IDs to run (optional)")


class RunResponse(BaseModel):
    """Schema for run response"""
    id: str
    agent_id: str
    dataset: str
    dataset_version: Optional[str]
    status: str
    total_tasks: int
    completed_tasks: int
    passed_tasks: int
    failed_tasks: int
    error_tasks: int
    total_cost: float
    avg_duration: Optional[float]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class RunListResponse(BaseModel):
    """Schema for list of runs"""
    runs: List[RunResponse]
    total: int


class TaskExecutionResponse(BaseModel):
    """Schema for task execution response"""
    id: str
    run_id: str
    task_id: str
    status: str
    patch: Optional[str]
    test_results: Optional[dict]
    cost: float
    duration: float
    steps_count: int
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ExecutionStepResponse(BaseModel):
    """Schema for execution step response"""
    id: str
    execution_id: str
    step_number: int
    step_type: str
    action: Optional[str]
    input_data: Optional[dict]
    output_data: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
