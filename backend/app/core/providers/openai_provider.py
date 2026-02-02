import httpx
from typing import List, Dict, Any, Optional
from tenacity import retry, stop_after_attempt, wait_exponential
import structlog

from app.core.providers.base import ModelProvider, ModelCapabilities, ChatResponse

logger = structlog.get_logger()


class OpenAIProvider(ModelProvider):
    """OpenAI API provider"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.client = httpx.AsyncClient(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=60.0
        )
    
    async def list_models(self) -> List[str]:
        """List available OpenAI models"""
        try:
            response = await self.client.get("/models")
            response.raise_for_status()
            data = response.json()
            
            # Filter to only GPT models
            models = [
                m["id"] for m in data["data"] 
                if any(prefix in m["id"] for prefix in ["gpt-4", "gpt-3.5"])
            ]
            return sorted(models)
        except Exception as e:
            logger.error("openai_list_models_failed", error=str(e))
            return []
    
    async def capabilities(self, model_name: str) -> ModelCapabilities:
        """Get model capabilities"""
        # Hardcoded capabilities for known models
        if "gpt-4o" in model_name:
            return ModelCapabilities(
                function_calling=True,
                vision=True,
                context_window=128000,
                max_output_tokens=16384,
                supports_seed=True
            )
        elif "gpt-4-turbo" in model_name:
            return ModelCapabilities(
                function_calling=True,
                vision=True,
                context_window=128000,
                max_output_tokens=4096,
                supports_seed=True
            )
        elif "gpt-4" in model_name:
            return ModelCapabilities(
                function_calling=True,
                vision=False,
                context_window=8192,
                max_output_tokens=4096,
                supports_seed=True
            )
        elif "gpt-3.5-turbo" in model_name:
            return ModelCapabilities(
                function_calling=True,
                vision=False,
                context_window=16385,
                max_output_tokens=4096,
                supports_seed=True
            )
        else:
            # Default capabilities
            return ModelCapabilities(
                function_calling=False,
                vision=False,
                context_window=4096,
                max_output_tokens=2048,
                supports_seed=False
            )
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        seed: Optional[int] = None,
        tools: Optional[List[Dict]] = None,
        **kwargs
    ) -> ChatResponse:
        """Generate chat completion with retry logic"""
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        
        if seed is not None:
            payload["seed"] = seed
        
        if tools:
            payload["tools"] = tools
        
        # Add any extra kwargs
        payload.update(kwargs)
        
        try:
            response = await self.client.post("/chat/completions", json=payload)
            response.raise_for_status()
            data = response.json()
            
            choice = data["choices"][0]
            message = choice["message"]
            
            return ChatResponse(
                content=message.get("content", ""),
                tool_calls=message.get("tool_calls"),
                usage=data.get("usage"),
                finish_reason=choice.get("finish_reason", "stop")
            )
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                logger.warning("openai_rate_limit", model=model)
                raise  # Retry will handle this
            else:
                logger.error("openai_api_error", status=e.response.status_code, error=str(e))
                raise
        except Exception as e:
            logger.error("openai_chat_failed", error=str(e))
            raise
    
    async def validate_connection(self) -> bool:
        """Test connection by listing models"""
        try:
            models = await self.list_models()
            return len(models) > 0
        except Exception as e:
            logger.error("openai_validation_failed", error=str(e))
            return False
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()
