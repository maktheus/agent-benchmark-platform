from celery import Task
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import asyncio
import uuid
import time
from datetime import datetime, timezone
import structlog

from app.worker.celery_app import celery
from app.core.runner.docker_manager import DockerManager
from app.core.runner.swebench import load_swebench_task, get_image_for_task
from app.core.agents.factory import AgentFactory
from app.core.providers import ProviderRegistry
from app.db.models.agent import AgentDB, RunDB, TaskExecutionDB, ExecutionStepDB
from app.db.models.model import ModelDB
from app.services.encryption import encryption_service
from app.config import settings
from sqlalchemy import select

logger = structlog.get_logger()


# Create async engine for Celery tasks
engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class CallbackTask(Task):
    """Base task with callbacks"""
    
    def on_success(self, retval, task_id, args, kwargs):
        logger.info("task_succeeded", task_id=task_id)
    
    def on_failure(self, exc, task_id, args, kwargs, einfo):
        logger.error("task_failed", task_id=task_id, error=str(exc))


@celery.task(bind=True, base=CallbackTask, max_retries=3)
def execute_task(self, run_id: str, task_id: str, agent_config: dict, model_config: dict):
    """Execute single benchmark task"""
    return _run_sync(_execute_task_async(run_id, task_id, agent_config, model_config))


async def _execute_task_async(run_id: str, task_id: str, agent_config: dict, model_config: dict):
    """Async implementation of task execution"""
    docker_mgr = None
    container = None
    
    try:
        # Load task from SWE-bench
        task = load_swebench_task(task_id)
        image = get_image_for_task(task_id)
        
        # Create Docker container
        docker_mgr = DockerManager()
        container = docker_mgr.create_container(image=image, task_id=task_id)
        
        # Setup repository
        success = docker_mgr.setup_repository(
            container,
            task["repo_url"],
            task["base_commit"]
        )
        
        if not success:
            raise RuntimeError("Failed to setup repository")
        
        # Create provider
        provider = ProviderRegistry.create_provider(
            provider_name=model_config["provider"],
            api_key=model_config.get("api_key"),
            base_url=model_config.get("base_url")
        )
        
        # Create agent via factory
        agent = AgentFactory.create(
            policy_type=agent_config.get("policy_type", "react"),
            provider=provider,
            system_prompt=agent_config["system_prompt"],
            tools=agent_config["tools"],
            policy_config=agent_config["policy_config"]
        )
        
        # Run agent
        start_time = time.time()
        result = await agent.run(
            task=task,
            model=model_config["model_name"],
            container=container
        )
        
        # Apply patch if generated
        patch_applied = False
        if result["patch"]:
            patch_applied = docker_mgr.apply_patch(container, result["patch"])
        
        # Run tests
        test_results = docker_mgr.run_tests(
            container,
            task.get("test_command", "pytest")
        )
        
        # Determine status
        if test_results["failed"] == 0 and test_results["errors"] == 0:
            status = "success"
        elif test_results["failed"] > 0:
            status = "failure"
        else:
            status = "error"
        
        duration = time.time() - start_time
        
        # Save results to database
        async with AsyncSessionLocal() as db:
            execution = TaskExecutionDB(
                id=uuid.uuid4(),
                run_id=uuid.UUID(run_id),
                task_id=task_id,
                status=status,
                patch=result["patch"],
                test_results=test_results,
                cost=result["total_cost"],
                duration=duration,
                steps_count=result["steps_count"],
                started_at=datetime.now(timezone.utc),
                completed_at=datetime.now(timezone.utc)
            )
            
            db.add(execution)
            
            # Save steps
            for step in result["steps"]:
                step_db = ExecutionStepDB(
                    id=uuid.uuid4(),
                    execution_id=execution.id,
                    step_number=step["step_number"],
                    step_type=step["step_type"],
                    action=step["action"],
                    input_data=step["input_data"],
                    output_data=str(step["output_data"]) if step["output_data"] is not None else None
                )
                db.add(step_db)
            
            await db.commit()
            
            # Update run statistics
            await _update_run_stats(db, run_id)
        
        await provider.close()
        
        logger.info(
            "task_completed",
            task_id=task_id,
            status=status,
            cost=result["total_cost"],
            duration=duration
        )
        
        return {
            "task_id": task_id,
            "status": status,
            "cost": result["total_cost"],
            "duration": duration
        }
        
    except Exception as e:
        logger.error("task_execution_failed", task_id=task_id, error=str(e))
        
        # Save error to database
        async with AsyncSessionLocal() as db:
            execution = TaskExecutionDB(
                id=uuid.uuid4(),
                run_id=uuid.UUID(run_id),
                task_id=task_id,
                status="error",
                error_message=str(e),
                cost=0.0,
                duration=0.0,
                steps_count=0
            )
            db.add(execution)
            await db.commit()
            
            await _update_run_stats(db, run_id)
        
        raise
        
    finally:
        # Cleanup
        if container and docker_mgr:
            docker_mgr.destroy_container(container)


async def _update_run_stats(db: AsyncSession, run_id: str):
    """Update run statistics"""
    run_uuid = uuid.UUID(run_id)
    
    # Get run
    result = await db.execute(select(RunDB).where(RunDB.id == run_uuid))
    run = result.scalar_one_or_none()
    
    if not run:
        return
    
    # Get all executions for this run
    result = await db.execute(
        select(TaskExecutionDB).where(TaskExecutionDB.run_id == run_uuid)
    )
    executions = result.scalars().all()
    
    # Calculate stats
    total = len(executions)
    passed = sum(1 for e in executions if e.status == "success")
    failed = sum(1 for e in executions if e.status == "failure")
    errors = sum(1 for e in executions if e.status == "error")
    total_cost = sum(e.cost for e in executions)
    avg_duration = sum(e.duration for e in executions) / total if total > 0 else 0
    
    # Update run
    run.completed_tasks = total
    run.passed_tasks = passed
    run.failed_tasks = failed
    run.error_tasks = errors
    run.total_cost = total_cost
    run.avg_duration = avg_duration
    
    # Update status
    if total >= run.total_tasks:
        run.status = "completed"
        run.completed_at = datetime.now(timezone.utc)
    else:
        run.status = "running"
    
    await db.commit()





@celery.task
def start_run(run_id: str, agent_id: str, task_ids: list[str]):
    """Start benchmark run by dispatching all tasks"""
    return _run_sync(_start_run_async(run_id, agent_id, task_ids))


def _run_sync(coro):
    """Helper to run async code from sync context (safe for nested loops)"""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
        
    if loop and loop.is_running():
        # In a loop (e.g. tests), schedule it
        return loop.create_task(coro)
    else:
        # Not in a loop (e.g. production worker), run it
        return asyncio.run(coro)


async def _start_run_async(run_id: str, agent_id: str, task_ids: list[str]):
    """Async implementation of run start"""
    try:
        async with AsyncSessionLocal() as db:
            # Get agent
            result = await db.execute(
                select(AgentDB).where(AgentDB.id == uuid.UUID(agent_id))
            )
            agent = result.scalar_one_or_none()
            
            if not agent:
                logger.error("agent_not_found", agent_id=agent_id)
                return
            
            # Get model
            result = await db.execute(
                select(ModelDB).where(ModelDB.id == agent.model_id)
            )
            model = result.scalar_one_or_none()
            
            if not model:
                logger.error("model_not_found", model_id=agent.model_id)
                return
            
            # Prepare configs
            agent_config = {
                "system_prompt": agent.system_prompt,
                "tools": agent.tools,
                "policy_config": agent.policy_config
            }
            
            # Decrypt API key
            api_key = None
            if model.api_key_encrypted:
                api_key = encryption_service.decrypt(model.api_key_encrypted)
            
            model_config = {
                "provider": model.provider,
                "model_name": model.model_name,
                "base_url": model.base_url,
                "api_key": api_key
            }
            
            # Update run status
            result = await db.execute(select(RunDB).where(RunDB.id == uuid.UUID(run_id)))
            run = result.scalar_one_or_none()
            if run:
                run.status = "running"
                run.started_at = datetime.now(timezone.utc).timestamp()
                await db.commit()
        
        # Dispatch tasks
        for task_id in task_ids:
            execute_task.delay(run_id, task_id, agent_config, model_config)
        
        logger.info("run_started", run_id=run_id, total_tasks=len(task_ids))
        
        return {"run_id": run_id, "tasks_dispatched": len(task_ids)}

    except Exception as e:
        logger.error("run_start_failed", error=str(e))
        import traceback
        traceback.print_exc()
        # Try to update run status to failed
        try:
            async with AsyncSessionLocal() as db:
                result = await db.execute(select(RunDB).where(RunDB.id == uuid.UUID(run_id)))
                run = result.scalar_one_or_none()
                if run:
                    run.status = "failed" 
                    run.error_message = str(e)
                    await db.commit()
        except:
            pass
