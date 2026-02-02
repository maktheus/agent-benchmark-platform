from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class ModelCapabilities:
    """Model capabilities"""
    function_calling: bool
    vision: bool
    context_window: int
    max_output_tokens: int
    supports_seed: bool


@dataclass
class ChatResponse:
    """Standardized chat response"""
    content: str
    tool_calls: Optional[List[Dict]] = None
    usage: Optional[Dict[str, int]] = None
    finish_reason: str = "stop"


class ModelProvider(ABC):
    """Abstract base class for model providers"""
    
    @abstractmethod
    async def list_models(self) -> List[str]:
        """List available models from the provider"""
        pass
    
    @abstractmethod
    async def capabilities(self, model_name: str) -> ModelCapabilities:
        """Return model capabilities"""
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    async def validate_connection(self) -> bool:
        """Test connection to provider"""
        pass
