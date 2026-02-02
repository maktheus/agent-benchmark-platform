import pytest
import httpx
from httpx import AsyncClient
import uuid
from unittest.mock import patch

@pytest.mark.asyncio
async def test_create_run_success(client: AsyncClient, respx_mock):
    # Arrange: Create model and agent first
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
    )
    model_resp = await client.post("/api/models", json={
        "name": "Run Test Model",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    })
    assert model_resp.status_code == 201, f"Model creation failed: {model_resp.text}"
    model_id = model_resp.json()["id"]
    
    agent_resp = await client.post("/api/agents", json={
        "name": "Run Test Agent",
        "model_id": model_id,
        "system_prompt": "You are a helpful assistant for testing runs.",
        "tools": ["search_file"],
        "policy": {
            "type": "react",
            "max_steps": 5,
            "max_cost": 1.0
        }
    })
    assert agent_resp.status_code == 201, f"Agent creation failed: {agent_resp.text}"
    agent_id = agent_resp.json()["id"]
    
    # Act: Mock Celery start_run.delay
    with patch("app.services.run_service.start_run.delay") as mock_delay:
        run_resp = await client.post("/api/runs", json={
            "agent_id": agent_id,
            "dataset": "lite"
        })
    
    # Assert
    assert run_resp.status_code == 201, f"Run creation failed: {run_resp.text}"
    data = run_resp.json()
    assert "id" in data
    assert data["status"] == "pending"
    mock_delay.assert_called_once()

@pytest.mark.asyncio
async def test_create_run_agent_not_found(client: AsyncClient):
    # Act
    run_resp = await client.post("/api/runs", json={
        "agent_id": str(uuid.uuid4()),
        "dataset": "lite"
    })
    
    # Assert
    assert run_resp.status_code == 400
    assert "Agent not found" in run_resp.json()["detail"]

@pytest.mark.asyncio
async def test_list_runs(client: AsyncClient, respx_mock):
    # Arrange: Create a run
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
    )
    model_resp = await client.post("/api/models", json={
        "name": "List Test Model",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    })
    assert model_resp.status_code == 201
    model_id = model_resp.json()["id"]
    
    agent_resp = await client.post("/api/agents", json={
        "name": "List Test Agent",
        "model_id": model_id,
        "system_prompt": "Testing list runs functionality.",
        "tools": [],
        "policy": {"type": "react"}
    })
    assert agent_resp.status_code == 201
    agent_id = agent_resp.json()["id"]
    
    with patch("app.services.run_service.start_run.delay"):
        await client.post("/api/runs", json={"agent_id": agent_id, "dataset": "lite"})
    
    # Act
    list_resp = await client.get("/api/runs")
    
    # Assert
    assert list_resp.status_code == 200
    runs = list_resp.json()["runs"]
    assert len(runs) >= 1

@pytest.mark.asyncio
async def test_get_run_details(client: AsyncClient, respx_mock):
    # Arrange: Create a run
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
    )
    model_resp = await client.post("/api/models", json={
        "name": "Detail Test Model",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    })
    assert model_resp.status_code == 201
    model_id = model_resp.json()["id"]
    
    agent_resp = await client.post("/api/agents", json={
        "name": "Detail Test Agent",
        "model_id": model_id,
        "system_prompt": "Testing run details retrieval.",
        "tools": [],
        "policy": {"type": "react"}
    })
    assert agent_resp.status_code == 201
    agent_id = agent_resp.json()["id"]
    
    with patch("app.services.run_service.start_run.delay"):
        run_resp = await client.post("/api/runs", json={"agent_id": agent_id, "dataset": "lite"})
    run_id = run_resp.json()["id"]
    
    # Act
    detail_resp = await client.get(f"/api/runs/{run_id}")
    
    # Assert
    assert detail_resp.status_code == 200
    assert detail_resp.json()["id"] == run_id

@pytest.mark.asyncio
async def test_get_run_tasks(client: AsyncClient, respx_mock):
    # Arrange: Create a run
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
    )
    model_resp = await client.post("/api/models", json={
        "name": "Tasks Test Model",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    })
    assert model_resp.status_code == 201
    model_id = model_resp.json()["id"]
    
    agent_resp = await client.post("/api/agents", json={
        "name": "Tasks Test Agent",
        "model_id": model_id,
        "system_prompt": "Testing run tasks list retrieval.",
        "tools": [],
        "policy": {"type": "react"}
    })
    assert agent_resp.status_code == 201
    agent_id = agent_resp.json()["id"]
    
    with patch("app.services.run_service.start_run.delay"):
        run_resp = await client.post("/api/runs", json={"agent_id": agent_id, "dataset": "lite"})
    run_id = run_resp.json()["id"]
    
    # Act
    # Tasks endpoint is /api/runs/{run_id}/tasks - wait, is it /executions?
    # backend/app/api/runs.py shows /api/runs/{run_id}/executions
    tasks_resp = await client.get(f"/api/runs/{run_id}/executions")
    
    # Assert
    assert tasks_resp.status_code == 200
    assert isinstance(tasks_resp.json(), list)
