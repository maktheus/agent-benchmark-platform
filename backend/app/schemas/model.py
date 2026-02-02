from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class ModelCapabilitiesSchema(BaseModel):
    """Model capabilities schema"""
    function_calling: bool
    vision: bool
    context_window: int
    max_output_tokens: int
    supports_seed: bool


class ModelCreate(BaseModel):
    """Schema for creating a model"""
    name: str = Field(..., min_length=1, max_length=255, description="Model display name")
    provider: str = Field(..., description="Provider name (openai, ollama, etc.)")
    model_name: str = Field(..., description="Model identifier (e.g., gpt-4o, llama3:70b)")
    base_url: Optional[str] = Field(None, description="Custom base URL (for Ollama, vLLM)")
    api_key: Optional[str] = Field(None, description="API key (for OpenAI, Anthropic)")
    default_params: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Default parameters")


class ModelUpdate(BaseModel):
    """Schema for updating a model"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    default_params: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class ModelResponse(BaseModel):
    """Schema for model response"""
    id: str
    name: str
    provider: str
    model_name: str
    base_url: Optional[str]
    capabilities: ModelCapabilitiesSchema
    default_params: Dict[str, Any]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ModelListResponse(BaseModel):
    """Schema for list of models"""
    models: list[ModelResponse]
    total: int


class ConnectionTestResponse(BaseModel):
    """Schema for connection test response"""
    success: bool
    message: str
    available_models: Optional[list[str]] = None
