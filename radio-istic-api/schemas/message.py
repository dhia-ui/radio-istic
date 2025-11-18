"""
Message schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List, Literal
from pydantic import BaseModel, Field

# Type alias for message type
MessageType = Literal['text', 'image', 'file', 'system']


class MessageSender(BaseModel):
    id: int
    first_name: str
    last_name: str
    avatar: Optional[str] = None
    
    class Config:
        from_attributes = True


class MessageCreate(BaseModel):
    conversation_id: int
    content: str
    type: MessageType = 'text'
    media_url: Optional[str] = None


class MessageUpdate(BaseModel):
    content: Optional[str] = None


class MessageResponse(BaseModel):
    id: int
    conversation_id: int
    sender_id: int
    sender: MessageSender
    content: str
    type: MessageType
    media_url: Optional[str] = None
    created_at: datetime
    is_read: bool = False
    
    class Config:
        from_attributes = True


class MessageListResponse(BaseModel):
    messages: List[MessageResponse]
    total: int
    conversation_id: int


class MessageReadUpdate(BaseModel):
    conversation_id: int  # Changed from message_id to conversation_id
    user_id: Optional[int] = None  # Optional, can use current_user
