import pytest
import httpx
from httpx import AsyncClient
from respx import MockRouter


@pytest.mark.asyncio
async def test_create_model_openai(client: AsyncClient, respx_mock: MockRouter):
    """Test creating an OpenAI model"""
    # Mock OpenAI API
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=httpx.Response(200, json={"data": [{"id": "gpt-4o"}]})
    )
    
    response = await client.post("/api/models", json={
        "name": "Test GPT-4o",
        "provider": "openai",
        "model_name": "gpt-4o",
        "api_key": "sk-test-key"
    })
    
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test GPT-4o"
    assert data["provider"] == "openai"
    assert "id" in data


@pytest.mark.asyncio
async def test_list_models(client: AsyncClient):
    """Test listing models"""
    response = await client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_create_model_invalid_provider(client: AsyncClient):
    """Test creating model with invalid provider"""
    response = await client.post("/api/models", json={
        "name": "Test Model",
        "provider": "invalid_provider",
        "model_name": "test",
        "api_key": "test"
    })
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_model_not_found(client: AsyncClient):
    """Test getting non-existent model"""
    response = await client.get("/api/models/00000000-0000-0000-0000-000000000000")
    assert response.status_code == 404
