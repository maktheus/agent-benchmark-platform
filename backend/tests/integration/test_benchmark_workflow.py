import pytest
import uuid
from unittest.mock import MagicMock, patch, AsyncMock
from app.worker.tasks import _execute_task_async
from app.db.models.agent import TaskExecutionDB, ExecutionStepDB

@pytest.mark.asyncio
@patch("app.worker.tasks.load_swebench_task")
@patch("app.worker.tasks.get_image_for_task")
@patch("app.worker.tasks.DockerManager")
@patch("app.core.providers.ProviderRegistry.create_provider")
async def test_benchmark_workflow_success(
    mock_create_provider,
    mock_docker_mgr_cls,
    mock_get_image,
    mock_load_task,
    db
):
    # Patch AsyncSessionLocal to use the test db session
    mock_session_factory = MagicMock()
    mock_session_factory.return_value.__aenter__.return_value = db
    mock_session_factory.return_value.__aexit__ = AsyncMock()

    with patch("app.worker.tasks.AsyncSessionLocal", mock_session_factory):
        # Arrange
        run_id = str(uuid.uuid4())
        task_id = "test-task-1"
        agent_config = {
            "system_prompt": "Expert dev giving long prompts",
            "tools": ["search_file", "edit_file"],
            "policy_type": "react",
            "policy_config": {"max_steps": 2, "max_cost": 1.0}
        }
        model_config = {"provider": "openai", "model_name": "gpt-4o"}
        
        # Mock data
        mock_load_task.return_value = {
            "task_id": task_id,
            "repo": "test/repo",
            "repo_url": "https://github.com/test/repo",
            "base_commit": "abc",
            "problem_statement": "Fix it",
            "test_command": "pytest"
        }
        mock_get_image.return_value = "test-image"
        
        # Mock Docker
        mock_docker_mgr = mock_docker_mgr_cls.return_value
        mock_container = MagicMock()
        mock_docker_mgr.create_container.return_value = mock_container
        mock_docker_mgr.setup_repository.return_value = True
        mock_docker_mgr.apply_patch.return_value = True
        mock_docker_mgr.run_tests.return_value = {"passed": 1, "failed": 0, "errors": 0}
        
        # Mock Provider
        mock_provider = AsyncMock()
        mock_create_provider.return_value = mock_provider
        
        # Mock LLM Response (ReAct loop)
        mock_provider.chat.side_effect = [
            AsyncMock(
                content="I will search first",
                tool_calls=[{
                    "id": "call_1",
                    "function": {"name": "search_file", "arguments": '{"pattern": "error"}'}
                }],
                finish_reason="tool_calls",
                usage={"prompt_tokens": 100, "completion_tokens": 50}
            ),
            AsyncMock(
                content="Fixed with a patch",
                tool_calls=None,
                finish_reason="stop",
                usage={"prompt_tokens": 200, "completion_tokens": 50}
            )
        ]
        
        # Act
        from app.db.models.model import ModelDB
        from app.db.models.agent import AgentDB, RunDB
        
        model = ModelDB(
            id=uuid.uuid4(),
            name="Test Model Workflow",
            provider="openai",
            model_name="gpt-4o",
            capabilities={"function_calling": True, "vision": False, "context_window": 128000, "max_output_tokens": 4096, "supports_seed": True}
        )
        db.add(model)
        
        agent = AgentDB(
            id=uuid.uuid4(),
            name="Test Agent Workflow",
            model_id=model.id,
            system_prompt=agent_config["system_prompt"],
            tools=agent_config["tools"],
            policy_type=agent_config["policy_type"],
            policy_config=agent_config["policy_config"]
        )
        db.add(agent)
        
        run = RunDB(
            id=uuid.UUID(run_id),
            agent_id=agent.id,
            dataset="lite",
            total_tasks=1,
            status="pending"
        )
        db.add(run)
        await db.commit()
        
        result = await _execute_task_async(run_id, task_id, agent_config, model_config)
        
        # Assert
        assert result["status"] == "success"
        
        # Verify DB records
        from sqlalchemy import select
        stmt = select(TaskExecutionDB).where(TaskExecutionDB.run_id == uuid.UUID(run_id))
        result_exec = await db.execute(stmt)
        execution = result_exec.scalar_one()
        assert execution.status == "success"
        assert execution.steps_count == 3

@pytest.mark.asyncio
@patch("app.worker.tasks.load_swebench_task")
@patch("app.worker.tasks.get_image_for_task")
@patch("app.worker.tasks.DockerManager")
@patch("app.core.providers.ProviderRegistry.create_provider")
async def test_benchmark_workflow_cost_limit(
    mock_create_provider,
    mock_docker_mgr_cls,
    mock_get_image,
    mock_load_task,
    db
):
    # Patch AsyncSessionLocal
    mock_session_factory = MagicMock()
    mock_session_factory.return_value.__aenter__.return_value = db
    mock_session_factory.return_value.__aexit__ = AsyncMock()

    with patch("app.worker.tasks.AsyncSessionLocal", mock_session_factory):
        # Arrange
        run_id = str(uuid.uuid4())
        task_id = "test-task-2"
        agent_config = {
            "system_prompt": "Expert dev thinking deep thoughts",
            "tools": ["search_file"],
            "policy_type": "react",
            "policy_config": {"max_steps": 10, "max_cost": 0.00000001}
        }
        model_config = {"provider": "openai", "model_name": "gpt-4o"}
        
        mock_load_task.return_value = {"task_id": task_id, "repo": "r", "repo_url": "u", "base_commit": "c", "problem_statement": "p"}
        mock_docker_mgr = mock_docker_mgr_cls.return_value
        mock_docker_mgr.setup_repository.return_value = True
        mock_docker_mgr.run_tests.return_value = {"passed": 0, "failed": 1, "errors": 0}
        
        mock_provider = AsyncMock()
        mock_create_provider.return_value = mock_provider
        mock_provider.chat.return_value = AsyncMock(
            content="Thinking...",
            tool_calls=None,
            finish_reason="stop",
            usage={"prompt_tokens": 1000, "completion_tokens": 1000}
        )
        
        from app.db.models.model import ModelDB
        from app.db.models.agent import AgentDB, RunDB
        
        model = ModelDB(
            id=uuid.uuid4(),
            name="Cost Model Workflow",
            provider="openai",
            model_name="gpt-4o",
            capabilities={"function_calling": True, "vision": False, "context_window": 128000, "max_output_tokens": 4096, "supports_seed": True}
        )
        db.add(model)
        
        agent = AgentDB(
            id=uuid.uuid4(),
            name="Cost Agent Workflow",
            model_id=model.id,
            system_prompt=agent_config["system_prompt"],
            tools=agent_config["tools"],
            policy_type=agent_config["policy_type"],
            policy_config=agent_config["policy_config"]
        )
        db.add(agent)
        
        run = RunDB(id=uuid.UUID(run_id), agent_id=agent.id, dataset="lite", total_tasks=1, status="pending")
        db.add(run)
        await db.commit()
        
        # Act
        result = await _execute_task_async(run_id, task_id, agent_config, model_config)
        
        # Assert
        assert result["status"] == "failure"
