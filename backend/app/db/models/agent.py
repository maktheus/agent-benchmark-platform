from sqlalchemy import Column, String, Text, Integer, Float, Boolean, TIMESTAMP, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid

from app.db.session import Base


class AgentDB(Base):
    """Agent table - stores agent configurations"""
    
    __tablename__ = "agents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    model_id = Column(UUID(as_uuid=True), ForeignKey("models.id"), nullable=False)
    system_prompt = Column(Text, nullable=False)
    tools = Column(JSONB, nullable=False, default=[])  # List of tool names
    policy_type = Column(String(50), nullable=False, default="react")  # react, plan_execute, reflection
    policy_config = Column(JSONB, nullable=False, default={})
    parameters = Column(JSONB, nullable=False, default={})  # temperature, seed, etc.
    version = Column(String(50), nullable=False, default="1.0")
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationship
    model = relationship("ModelDB", backref="agents")
    
    def __repr__(self):
        return f"<Agent {self.name} (v{self.version})>"


class RunDB(Base):
    """Run table - stores benchmark run metadata"""
    
    __tablename__ = "runs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)
    dataset = Column(String(100), nullable=False)  # swe-bench-lite, swe-bench-verified, etc.
    dataset_version = Column(String(50), nullable=True)
    status = Column(String(50), nullable=False, default="pending")  # pending, running, completed, failed
    total_tasks = Column(Integer, nullable=False, default=0)
    completed_tasks = Column(Integer, nullable=False, default=0)
    passed_tasks = Column(Integer, nullable=False, default=0)
    failed_tasks = Column(Integer, nullable=False, default=0)
    error_tasks = Column(Integer, nullable=False, default=0)
    total_cost = Column(Float, nullable=False, default=0.0)
    avg_duration = Column(Float, nullable=True)  # Average task duration in seconds
    started_at = Column(TIMESTAMP(timezone=True), nullable=True)
    completed_at = Column(TIMESTAMP(timezone=True), nullable=True)
    celery_task_id = Column(String(255), nullable=True)  # ID of the start_run task
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    # Relationship
    agent = relationship("AgentDB", backref="runs")
    
    def __repr__(self):
        return f"<Run {self.id} ({self.status})>"


class TaskExecutionDB(Base):
    """Task execution table - stores individual task results"""
    
    __tablename__ = "task_executions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    run_id = Column(UUID(as_uuid=True), ForeignKey("runs.id"), nullable=False)
    task_id = Column(String(255), nullable=False)  # e.g., "django__django-11001"
    celery_task_id = Column(String(255), nullable=True)  # ID of the execute_task task
    status = Column(String(50), nullable=False)  # success, failure, error, timeout
    patch = Column(Text, nullable=True)  # Generated patch
    test_results = Column(JSONB, nullable=True)  # Test results
    cost = Column(Float, nullable=False, default=0.0)
    duration = Column(Float, nullable=False, default=0.0)  # Duration in seconds
    steps_count = Column(Integer, nullable=False, default=0)
    error_message = Column(Text, nullable=True)
    started_at = Column(TIMESTAMP(timezone=True), nullable=True)
    completed_at = Column(TIMESTAMP(timezone=True), nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    # Relationship
    run = relationship("RunDB", backref="executions")
    
    def __repr__(self):
        return f"<TaskExecution {self.task_id} ({self.status})>"


class ExecutionStepDB(Base):
    """Execution step table - stores agent trace steps"""
    
    __tablename__ = "execution_steps"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    execution_id = Column(UUID(as_uuid=True), ForeignKey("task_executions.id"), nullable=False)
    step_number = Column(Integer, nullable=False)
    step_type = Column(String(50), nullable=False)  # thought, action, observation
    action = Column(String(100), nullable=True)  # Tool name
    input_data = Column(JSONB, nullable=True)  # Tool input
    output_data = Column(Text, nullable=True)  # Tool output
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    
    # Relationship
    execution = relationship("TaskExecutionDB", backref="steps")
    
    def __repr__(self):
        return f"<Step {self.step_number} ({self.step_type})>"
