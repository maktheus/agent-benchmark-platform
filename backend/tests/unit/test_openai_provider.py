import pytest
from httpx import Response
from respx import MockRouter

from app.core.providers.openai_provider import OpenAIProvider
from app.core.providers.base import ChatResponse


@pytest.mark.asyncio
async def test_openai_list_models(respx_mock: MockRouter):
    """Test OpenAI list models"""
    provider = OpenAIProvider(api_key="test-key")
    
    respx_mock.get("https://api.openai.com/v1/models").mock(
        return_value=Response(200, json={
            "data": [
                {"id": "gpt-4o"},
                {"id": "gpt-4-turbo"},
                {"id": "gpt-3.5-turbo"},
                {"id": "whisper-1"},  # Should be filtered out
            ]
        })
    )
    
    models = await provider.list_models()
    
    assert "gpt-4o" in models
    assert "gpt-4-turbo" in models
    assert "gpt-3.5-turbo" in models
    assert "whisper-1" not in models
    
    await provider.close()


@pytest.mark.asyncio
async def test_openai_chat(respx_mock: MockRouter):
    """Test OpenAI chat completion"""
    provider = OpenAIProvider(api_key="test-key")
    
    respx_mock.post("https://api.openai.com/v1/chat/completions").mock(
        return_value=Response(200, json={
            "choices": [{
                "message": {"content": "Hello!"},
                "finish_reason": "stop"
            }],
            "usage": {"total_tokens": 10}
        })
    )
    
    response = await provider.chat(
        messages=[{"role": "user", "content": "Hi"}],
        model="gpt-4o"
    )
    
    assert isinstance(response, ChatResponse)
    assert response.content == "Hello!"
    assert response.usage["total_tokens"] == 10
    
    await provider.close()


@pytest.mark.asyncio
async def test_openai_capabilities():
    """Test OpenAI capabilities detection"""
    provider = OpenAIProvider(api_key="test-key")
    
    caps = await provider.capabilities("gpt-4o")
    
    assert caps.function_calling is True
    assert caps.vision is True
    assert caps.context_window == 128000
    
    await provider.close()
