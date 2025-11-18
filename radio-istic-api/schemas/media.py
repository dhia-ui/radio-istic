"""
Media schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class MediaCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    url: str
    type: str = Field(..., max_length=50)


class MediaUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    url: Optional[str] = None
    type: Optional[str] = Field(None, max_length=50)


class MediaResponse(BaseModel):
    id: int
    title: str
    url: str
    type: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class MediaListResponse(BaseModel):
    media: List[MediaResponse]
    total: int
