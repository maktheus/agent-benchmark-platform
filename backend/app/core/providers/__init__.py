from typing import Dict, Type
from app.core.providers.base import ModelProvider
from app.core.providers.openai_provider import OpenAIProvider
from app.core.providers.ollama_provider import OllamaProvider


class ProviderRegistry:
    """Registry for model providers"""
    
    _providers: Dict[str, Type[ModelProvider]] = {
        "openai": OpenAIProvider,
        "ollama": OllamaProvider,
    }
    
    @classmethod
    def get_provider_class(cls, provider_name: str) -> Type[ModelProvider]:
        """Get provider class by name"""
        if provider_name not in cls._providers:
            raise ValueError(f"Unknown provider: {provider_name}")
        return cls._providers[provider_name]
    
    @classmethod
    def create_provider(
        cls,
        provider_name: str,
        api_key: str | None = None,
        base_url: str | None = None
    ) -> ModelProvider:
        """Create provider instance"""
        provider_class = cls.get_provider_class(provider_name)
        
        if provider_name == "openai":
            if not api_key:
                raise ValueError("OpenAI requires api_key")
            return provider_class(api_key=api_key, base_url=base_url or "https://api.openai.com/v1")
        
        elif provider_name == "ollama":
            return provider_class(base_url=base_url or "http://localhost:11434")
        
        else:
            raise ValueError(f"Provider {provider_name} not implemented")
    
    @classmethod
    def list_providers(cls) -> list[str]:
        """List available providers"""
        return list(cls._providers.keys())


__all__ = ["ProviderRegistry", "ModelProvider", "OpenAIProvider", "OllamaProvider"]
