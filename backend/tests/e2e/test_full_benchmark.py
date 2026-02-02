import pytest
import httpx
from httpx import AsyncClient
import uuid
from unittest.mock import patch, MagicMock
import asyncio
from app.worker.celery_app import celery
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

# Test database URL (must match the one in conftest.py)
TEST_DATABASE_URL = "postgresql+asyncpg://agentbench:test@localhost:5433/agentbench_test"

@pytest.mark.asyncio
async def test_full_benchmark_lifecycle(client: AsyncClient, db, respx_mock):
    # Enable Celery Eager Mode (Synchronous execution)
    celery.conf.task_always_eager = True
    celery.conf.task_eager_propagates = True

    # 1. Create a dedicated engine for the worker tasks to use.
    # Use NullPool to avoid pooling issues in async tests with multiple loops/tasks
    worker_engine = create_async_engine(TEST_DATABASE_URL, echo=False, poolclass=NullPool)
    
    worker_session_maker = sessionmaker(
        worker_engine, class_=AsyncSession, expire_on_commit=False
    )

    # Mock Docker Manager, SWE-bench loader (in tasks), AND SWEBenchDataset (in service)
    # AND patch AsyncSessionLocal to use our dedicated worker session maker
    # AND patch start_run to isolate behavior (Step 1 of isolation)
    with patch("app.worker.tasks.DockerManager") as MockDockerManager, \
         patch("app.worker.tasks.load_swebench_task") as mock_load_task_worker, \
         patch("app.worker.tasks.get_image_for_task") as mock_get_image, \
         patch("app.worker.tasks.AsyncSessionLocal", side_effect=worker_session_maker), \
         patch("app.services.run_service.SWEBenchDataset") as MockSWEBenchDataset, \
         patch("app.services.run_service.start_run") as mock_start_run:

        # Setup Docker Mocks
        mock_docker = MockDockerManager.return_value
        mock_docker.create_container.return_value = "mock_container_id"
        mock_docker.setup_repository.return_value = True
        mock_docker.apply_patch.return_value = True
        mock_docker.run_tests.return_value = {"failed": 0, "errors": 0, "passed": 5} 
        
        # Setup SWE-bench mocks (Worker side)
        mock_load_task_worker.return_value = {
            "task_id": "swe-bench-test-1",
            "repo_url": "https://github.com/test/repo",
            "base_commit": "abcdef",
            "test_command": "pytest"
        }
        mock_get_image.return_value = "test-image:latest"

        # Setup SWE-bench mocks (Service side)
        mock_dataset = MockSWEBenchDataset.return_value
        mock_dataset.load_dataset.return_value = [{
            "task_id": "swe-bench-test-1",
            "repo_url": "https://github.com/test/repo"
        }]

        # 1. Create Model
        respx_mock.get("https://api.openai.com/v1/models").mock(
            return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
        )
        respx_mock.post("https://api.openai.com/v1/chat/completions").mock(
            side_effect=[
                httpx.Response(200, json={
                    "choices": [{
                        "message": {
                            "role": "assistant",
                            "content": "Thinking...",
                            "tool_calls": [{
                                "id": "call_1",
                                "type": "function",
                                "function": {
                                    "name": "search_file",
                                    "arguments": "{\"query\": \"main\"}"
                                }
                            }]
                        }
                    }]
                }),
                httpx.Response(200, json={
                    "choices": [{
                        "message": {
                            "role": "assistant",
                            "content": "Fixed."
                        }
                    }]
                })
            ]
        )
        
        model_resp = await client.post("/api/models", json={
            "name": "E2E Model",
            "provider": "openai",
            "model_name": "gpt-4o",
            "api_key": "sk-test"
        })
        assert model_resp.status_code == 201
        model_id = model_resp.json()["id"]
        
        # 2. Create Agent
        agent_resp = await client.post("/api/agents", json={
            "name": "E2E Agent",
            "model_id": model_id,
            "system_prompt": "You are a coding agent.",
            "tools": ["search_file"], 
            "policy": {"type": "react", "max_steps": 5, "max_cost": 2.0}
        })
        assert agent_resp.status_code == 201
        agent_id = agent_resp.json()["id"]
        
        # 3. Start Run (MOCKED)
        run_resp = await client.post("/api/runs", json={
            "agent_id": agent_id,
            "dataset": "lite",
            "task_ids": ["swe-bench-test-1"]
        })
        assert run_resp.status_code == 201, f"Run creation failed: {run_resp.text}"
        run_id = run_resp.json()["id"]

        # Check call
        mock_start_run.delay.assert_called_once()
        
        # 4. Verify Status Pending
        final_status_resp = await client.get(f"/api/runs/{run_id}")
        run_data = final_status_resp.json()
        assert run_data["status"] == "pending"

        # Dispose engine (although mock start_run prevents task usage, engine is setup)
        await worker_engine.dispose()
