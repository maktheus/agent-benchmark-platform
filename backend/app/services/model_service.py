from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import uuid
import structlog

from app.db.models.model import ModelDB
from app.db.repositories.model_repository import ModelRepository
from app.schemas.model import ModelCreate, ModelUpdate
from app.core.providers import ProviderRegistry
from app.services.encryption import encryption_service

logger = structlog.get_logger()


class ModelService:
    """Service for managing models"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = ModelRepository(db)
    
    async def create(self, model_data: ModelCreate) -> ModelDB:
        """Create a new model"""
        # Validate provider
        if model_data.provider not in ProviderRegistry.list_providers():
            raise ValueError(f"Unknown provider: {model_data.provider}")
        
        # Create provider instance to get capabilities
        provider = ProviderRegistry.create_provider(
            provider_name=model_data.provider,
            api_key=model_data.api_key,
            base_url=model_data.base_url
        )
        
        # Validate connection
        is_valid = await provider.validate_connection()
        if not is_valid:
            raise ValueError(f"Failed to connect to {model_data.provider}")
        
        # Get capabilities
        capabilities = await provider.capabilities(model_data.model_name)
        
        # Encrypt API key if provided
        api_key_encrypted = None
        if model_data.api_key:
            api_key_encrypted = encryption_service.encrypt(model_data.api_key)
        
        # Create model
        model = await self.repo.create({
            "id": uuid.uuid4(),
            "name": model_data.name,
            "provider": model_data.provider,
            "model_name": model_data.model_name,
            "base_url": model_data.base_url,
            "api_key_encrypted": api_key_encrypted,
            "capabilities": {
                "function_calling": capabilities.function_calling,
                "vision": capabilities.vision,
                "context_window": capabilities.context_window,
                "max_output_tokens": capabilities.max_output_tokens,
                "supports_seed": capabilities.supports_seed,
            },
            "default_params": model_data.default_params or {},
            "is_active": True
        })
        
        await self.db.flush()
        await self.db.refresh(model)
        
        logger.info("model_created", model_id=str(model.id), name=model.name)
        
        await provider.close()
        return model
    
    async def get(self, model_id: uuid.UUID) -> Optional[ModelDB]:
        """Get model by ID"""
        return await self.repo.get(model_id)
    
    async def list_all(self, active_only: bool = False) -> List[ModelDB]:
        """List all models"""
        if active_only:
            return await self.repo.get_active()
        return await self.repo.list_all()
    
    async def update(self, model_id: uuid.UUID, model_data: ModelUpdate) -> Optional[ModelDB]:
        """Update model"""
        model = await self.get(model_id)
        if not model:
            return None
        
        update_data = {}
        if model_data.name is not None:
            update_data["name"] = model_data.name
        if model_data.base_url is not None:
            update_data["base_url"] = model_data.base_url
        if model_data.api_key is not None:
            update_data["api_key_encrypted"] = encryption_service.encrypt(model_data.api_key)
        if model_data.default_params is not None:
            update_data["default_params"] = model_data.default_params
        if model_data.is_active is not None:
            update_data["is_active"] = model_data.is_active
        
        updated_model = await self.repo.update(model_id, update_data)
        if updated_model:
            await self.db.flush()
        
        logger.info("model_updated", model_id=str(model_id))
        return updated_model
    
    async def delete(self, model_id: uuid.UUID) -> bool:
        """Delete model"""
        success = await self.repo.delete(model_id)
        if success:
            await self.db.flush()
        
        logger.info("model_deleted", model_id=str(model_id))
        return success
    
    async def test_credentials(self, model_data: ModelCreate) -> tuple[bool, str, List[str]]:
        """Test model connection with provided credentials"""
        try:
            # Create provider
            provider = ProviderRegistry.create_provider(
                provider_name=model_data.provider,
                api_key=model_data.api_key,
                base_url=model_data.base_url
            )
            
            # Test connection
            is_valid = await provider.validate_connection()
            
            if is_valid:
                available_models = await provider.list_models()
                await provider.close()
                return True, "Connection successful", available_models
            else:
                await provider.close()
                return False, "Connection failed", []
        except Exception as e:
            logger.error("connection_test_failed", error=str(e))
            return False, f"Connection failed: {str(e)}", []

    async def test_connection(self, model_id: uuid.UUID) -> tuple[bool, str, List[str]]:
        """Test model connection"""
        model = await self.get(model_id)
        if not model:
            return False, "Model not found", []
        
        # Decrypt API key
        api_key = None
        if model.api_key_encrypted:
            api_key = encryption_service.decrypt(model.api_key_encrypted)
        
        # Create provider
        provider = ProviderRegistry.create_provider(
            provider_name=model.provider,
            api_key=api_key,
            base_url=model.base_url
        )
        
        # Test connection
        is_valid = await provider.validate_connection()
        
        if is_valid:
            available_models = await provider.list_models()
            await provider.close()
            return True, "Connection successful", available_models
        else:
            await provider.close()
            return False, "Connection failed", []
