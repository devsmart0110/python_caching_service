"""Database models for caching service."""
from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class TransformerCache(SQLModel, table=True):
    """Cache for transformer function results."""
    __tablename__ = "transformer_cache"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    input_string: str = Field(unique=True, index=True)
    transformed_string: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Payload(SQLModel, table=True):
    """Stored payload with identifier."""
    __tablename__ = "payloads"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    payload_id: str = Field(unique=True, index=True)  # UUID or hash identifier
    list_1_hash: str = Field(index=True)  # Hash of list_1 for lookup
    list_2_hash: str = Field(index=True)  # Hash of list_2 for lookup
    output: str  # The interleaved transformed output
    created_at: datetime = Field(default_factory=datetime.utcnow)

