"""
Sponsor schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class SponsorCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    logo: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None


class SponsorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    logo: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None


class SponsorResponse(BaseModel):
    id: int
    name: str
    logo: Optional[str] = None
    description: Optional[str] = None
    website: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class SponsorListResponse(BaseModel):
    sponsors: List[SponsorResponse]
    total: int
