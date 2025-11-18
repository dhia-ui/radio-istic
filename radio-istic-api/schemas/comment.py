"""
Comment schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class CommentAuthor(BaseModel):
    id: int
    first_name: str
    last_name: str
    avatar: Optional[str] = None
    
    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    event_id: int
    content: str = Field(..., min_length=1)
    parent_comment_id: Optional[int] = None


class CommentUpdate(BaseModel):
    content: str = Field(..., min_length=1)


class CommentResponse(BaseModel):
    id: int
    event_id: int
    user_id: int
    user: CommentAuthor
    content: str
    parent_comment_id: Optional[int] = None
    likes_count: int = 0
    replies_count: int = 0
    edited: bool = False
    edited_at: Optional[datetime] = None
    created_at: datetime
    is_liked: bool = False  # Whether current user liked this comment
    
    class Config:
        from_attributes = True


class CommentListResponse(BaseModel):
    comments: List[CommentResponse]
    total: int
    event_id: int


class CommentLikeToggle(BaseModel):
    comment_id: int
    user_id: Optional[int] = None  # Optional, can use current_user
