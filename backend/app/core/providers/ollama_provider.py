import httpx
from typing import List, Dict, Any, Optional
import structlog

from app.core.providers.base import ModelProvider, ModelCapabilities, ChatResponse

logger = structlog.get_logger()


class OllamaProvider(ModelProvider):
    """Ollama local model provider"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(base_url=base_url, timeout=120.0)
    
    async def list_models(self) -> List[str]:
        """List available Ollama models"""
        try:
            response = await self.client.get("/api/tags")
            response.raise_for_status()
            data = response.json()
            
            models = [m["name"] for m in data.get("models", [])]
            return sorted(models)
        except Exception as e:
            logger.error("ollama_list_models_failed", error=str(e))
            return []
    
    async def capabilities(self, model_name: str) -> ModelCapabilities:
        """Get model capabilities"""
        try:
            response = await self.client.post("/api/show", json={"name": model_name})
            response.raise_for_status()
            data = response.json()
            
            # Parse modelfile for context window (basic heuristic)
            context_window = 8192  # Default
            if "llama3" in model_name.lower():
                context_window = 8192
            elif "codellama" in model_name.lower():
                context_window = 16384
            
            return ModelCapabilities(
                function_calling=False,  # Ollama doesn't natively support function calling
                vision=False,  # Most Ollama models don't support vision
                context_window=context_window,
                max_output_tokens=4096,
                supports_seed=True
            )
        except Exception as e:
            logger.error("ollama_capabilities_failed", error=str(e))
            # Return default capabilities
            return ModelCapabilities(
                function_calling=False,
                vision=False,
                context_window=8192,
                max_output_tokens=4096,
                supports_seed=True
            )
    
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
        """Generate chat completion"""
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        
        if seed is not None:
            payload["options"]["seed"] = seed
        
        try:
            response = await self.client.post("/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()
            
            return ChatResponse(
                content=data["message"]["content"],
                tool_calls=None,  # Ollama doesn't support tool calls natively
                usage={
                    "prompt_tokens": data.get("prompt_eval_count", 0),
                    "completion_tokens": data.get("eval_count", 0),
                    "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
                },
                finish_reason="stop"
            )
        except Exception as e:
            logger.error("ollama_chat_failed", error=str(e))
            raise
    
    async def validate_connection(self) -> bool:
        """Test connection by listing models"""
        try:
            models = await self.list_models()
            return len(models) > 0
        except Exception as e:
            logger.error("ollama_validation_failed", error=str(e))
            return False
    
    async def close(self):
        """Close HTTP client"""
        await self.client.aclose()
