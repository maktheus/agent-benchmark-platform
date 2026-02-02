from sqlalchemy import Column, String, Text, Boolean, TIMESTAMP, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid

from app.db.session import Base


class ModelDB(Base):
    """Model table - stores registered LLM models"""
    
    __tablename__ = "models"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    provider = Column(String(50), nullable=False)  # openai, anthropic, ollama, vllm
    model_name = Column(String(255), nullable=False)
    base_url = Column(String(512), nullable=True)  # For Ollama, vLLM
    api_key_encrypted = Column(Text, nullable=True)  # Encrypted API key
    capabilities = Column(JSONB, nullable=False, default={})
    default_params = Column(JSONB, nullable=True, default={})
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<Model {self.name} ({self.provider})>"
