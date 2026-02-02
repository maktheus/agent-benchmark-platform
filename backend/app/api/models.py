from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import uuid

from app.db.session import get_db
from app.schemas.model import (
    ModelCreate,
    ModelUpdate,
    ModelResponse,
    ModelListResponse,
    ConnectionTestResponse,
    ModelCapabilitiesSchema
)
from app.services.model_service import ModelService

router = APIRouter()


def get_model_service(db: AsyncSession = Depends(get_db)) -> ModelService:
    """Dependency for model service"""
    return ModelService(db)


@router.post("/models", response_model=ModelResponse, status_code=status.HTTP_201_CREATED)
async def create_model(
    model_data: ModelCreate,
    service: ModelService = Depends(get_model_service)
):
    """Create a new model"""
    try:
        model = await service.create(model_data)
        return ModelResponse(
            id=str(model.id),
            name=model.name,
            provider=model.provider,
            model_name=model.model_name,
            base_url=model.base_url,
            capabilities=ModelCapabilitiesSchema(**model.capabilities),
            default_params=model.default_params,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/models", response_model=ModelListResponse)
async def list_models(
    active_only: bool = False,
    service: ModelService = Depends(get_model_service)
):
    """List all models"""
    models = await service.list_all(active_only=active_only)
    
    return ModelListResponse(
        models=[
            ModelResponse(
                id=str(m.id),
                name=m.name,
                provider=m.provider,
                model_name=m.model_name,
                base_url=m.base_url,
                capabilities=ModelCapabilitiesSchema(**m.capabilities),
                default_params=m.default_params,
                is_active=m.is_active,
                created_at=m.created_at,
                updated_at=m.updated_at
            )
            for m in models
        ],
        total=len(models)
    )


@router.get("/models/{model_id}", response_model=ModelResponse)
async def get_model(
    model_id: str,
    service: ModelService = Depends(get_model_service)
):
    """Get model by ID"""
    try:
        model_uuid = uuid.UUID(model_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid model ID")
    
    model = await service.get(model_uuid)
    if not model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model not found")
    
    return ModelResponse(
        id=str(model.id),
        name=model.name,
        provider=model.provider,
        model_name=model.model_name,
        base_url=model.base_url,
        capabilities=ModelCapabilitiesSchema(**model.capabilities),
        default_params=model.default_params,
        is_active=model.is_active,
        created_at=model.created_at,
        updated_at=model.updated_at
    )


@router.put("/models/{model_id}", response_model=ModelResponse)
async def update_model(
    model_id: str,
    model_data: ModelUpdate,
    service: ModelService = Depends(get_model_service)
):
    """Update model"""
    try:
        model_uuid = uuid.UUID(model_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid model ID")
    
    model = await service.update(model_uuid, model_data)
    if not model:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model not found")
    
    return ModelResponse(
        id=str(model.id),
        name=model.name,
        provider=model.provider,
        model_name=model.model_name,
        base_url=model.base_url,
        capabilities=ModelCapabilitiesSchema(**model.capabilities),
        default_params=model.default_params,
        is_active=model.is_active,
        created_at=model.created_at,
        updated_at=model.updated_at
    )


@router.delete("/models/{model_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_model(
    model_id: str,
    service: ModelService = Depends(get_model_service)
):
    """Delete model"""
    try:
        model_uuid = uuid.UUID(model_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid model ID")
    
    success = await service.delete(model_uuid)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Model not found")


@router.post("/models/test-credentials", response_model=ConnectionTestResponse)
async def test_model_credentials(
    model_data: ModelCreate,
    service: ModelService = Depends(get_model_service)
):
    """Test model connection with provided credentials"""
    success, message, available_models = await service.test_credentials(model_data)
    
    return ConnectionTestResponse(
        success=success,
        message=message,
        available_models=available_models if success else None
    )


@router.post("/models/{model_id}/test", response_model=ConnectionTestResponse)
async def test_model_connection(
    model_id: str,
    service: ModelService = Depends(get_model_service)
):
    """Test model connection"""
    try:
        model_uuid = uuid.UUID(model_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid model ID")
    
    success, message, available_models = await service.test_connection(model_uuid)
    
    return ConnectionTestResponse(
        success=success,
        message=message,
        available_models=available_models if success else None
    )
