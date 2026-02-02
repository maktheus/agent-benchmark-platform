import pytest
import httpx
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_list_tools(client: AsyncClient):
    """Test listing available tools"""
    response = await client.get("/api/tools")
    assert response.status_code == 200
    data = response.json()
    assert "tools" in data
    assert len(data["tools"]) > 0
    
    # Check tool structure
    tool = data["tools"][0]
    assert "name" in tool
    assert "description" in tool
    assert "parameters" in tool


@pytest.mark.asyncio
async def test_create_agent(client: AsyncClient, respx_mock):
    """Test creating an agent"""
    # First create a model
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
    )
    
    model_response = await client.post("/api/models", json={
        "name": "Test Model",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    })
    assert model_response.status_code == 201, f"Model creation failed: {model_response.text}"
    model_id = model_response.json()["id"]
    
    # Create agent
    response = await client.post("/api/agents", json={
        "name": "Test Agent",
        "model_id": model_id,
        "system_prompt": "You are a helpful assistant",
        "tools": ["search_file", "read_file"],
        "policy": {
            "type": "react",
            "max_steps": 50,
            "max_cost": 10.0
        }
    })
    
    assert response.status_code == 201, f"Agent creation failed: {response.text}"
    data = response.json()
    assert data["name"] == "Test Agent"
    assert data["model_id"] == model_id
    assert len(data["tools"]) == 2


@pytest.mark.asyncio
async def test_create_agent_invalid_tool(client: AsyncClient, respx_mock):
    """Test creating agent with invalid tool"""
    # Create model first
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
    )
    
    model_response = await client.post("/api/models", json={
        "name": "Test Model",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test"
    })
    assert model_response.status_code == 201, f"Model creation failed: {model_response.text}"
    model_id = model_response.json()["id"]
    
    # Try to create agent with invalid tool
    response = await client.post("/api/agents", json={
        "name": "Test Agent",
        "model_id": model_id,
        "system_prompt": "This is a long enough system prompt",
        "tools": ["invalid_tool"],
        "policy": {
            "type": "react",
            "max_steps": 50,
            "max_cost": 10.0
        }
    })
    
    assert response.status_code == 400, f"Expected 400 but got {response.status_code}: {response.text}"
