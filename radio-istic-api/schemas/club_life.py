"""
Club Life schemas for request/response validation - NORMALIZED STRUCTURE.
"""
from datetime import datetime, date
from typing import Optional, List, Literal
from pydantic import BaseModel, Field


# ========== POST SCHEMAS ==========

class PostCreate(BaseModel):
    type: Literal['announcement', 'activity', 'achievement', 'news', 'general']
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    date: Optional[date] = None


class PostUpdate(BaseModel):
    type: Optional[Literal['announcement', 'activity', 'achievement', 'news', 'general']] = None
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    date: Optional[date] = None


class AuthorInfo(BaseModel):
    id: int
    first_name: str
    last_name: str
    avatar: Optional[str] = None
    
    class Config:
        from_attributes = True


class VoteCounts(BaseModel):
    up: int = 0
    down: int = 0


class PostResponse(BaseModel):
    id: int
    type: str
    title: str
    description: Optional[str] = None
    date: Optional[date] = None
    author_id: int
    author: Optional[AuthorInfo] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    vote_counts: Optional[VoteCounts] = None
    user_vote: Optional[Literal['up', 'down']] = None
    comment_count: Optional[int] = 0
    
    class Config:
        from_attributes = True


class PostListResponse(BaseModel):
    posts: List[PostResponse]
    total: int
    page: int
    page_size: int


# ========== VOTE SCHEMAS ==========

class VoteRequest(BaseModel):
    vote_type: Literal['up', 'down']


class VoteResponse(BaseModel):
    post_id: int
    user_vote: Optional[Literal['up', 'down']]
    vote_counts: VoteCounts


# ========== COMMENT SCHEMAS ==========

class CommentCreate(BaseModel):
    content: str = Field(..., min_length=1)
    parent_comment_id: Optional[int] = None


class CommentUpdate(BaseModel):
    content: str = Field(..., min_length=1)


class CommentUser(BaseModel):
    id: int
    first_name: str
    last_name: str
    avatar: Optional[str] = None
    
    class Config:
        from_attributes = True


class CommentResponse(BaseModel):
    id: int
    post_id: int
    user_id: int
    user: Optional[CommentUser] = None
    content: str
    parent_comment_id: Optional[int] = None
    edited: bool = False
    edited_at: Optional[datetime] = None
    created_at: datetime
    like_count: Optional[int] = 0
    is_liked: Optional[bool] = False
    
    class Config:
        from_attributes = True


class CommentListResponse(BaseModel):
    comments: List[CommentResponse]
    total: int


# ========== STATS SCHEMAS ==========

class ClubLifeStatsResponse(BaseModel):
    total_posts: int
    total_votes: int
    total_comments: int
    posts_by_type: dict
