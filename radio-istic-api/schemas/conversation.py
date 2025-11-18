"""
Conversation schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class ConversationParticipant(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    avatar: Optional[str] = None
    
    class Config:
        from_attributes = True


class ConversationCreate(BaseModel):
    is_group: bool = False
    group_name: Optional[str] = Field(None, max_length=200)
    participant_ids: List[int] = Field(..., min_length=1)


class ConversationUpdate(BaseModel):
    group_name: Optional[str] = Field(None, max_length=200)
    participant_ids: Optional[List[int]] = None


class ConversationResponse(BaseModel):
    id: int
    is_group: bool
    group_name: Optional[str] = None
    last_message_timestamp: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    participants: List[ConversationParticipant] = []
    unread_count: int = 0
    
    class Config:
        from_attributes = True


class ConversationListResponse(BaseModel):
    conversations: List[ConversationResponse]
    total: int
