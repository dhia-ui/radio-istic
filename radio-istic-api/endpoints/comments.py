"""
Comments endpoints.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from db.session import get_db
from utils.dependencies import get_current_user
from repository.comment import CommentRepository
from schemas.comment import (
    CommentCreate, CommentUpdate, CommentResponse, CommentListResponse
)
from models.user import User
from exceptions.handlers import AuthorizationError

router = APIRouter(prefix="/comments", tags=["Comments"])


@router.get("", response_model=CommentListResponse)
def get_event_comments(
    event_id: int = Query(..., description="Event ID to get comments for"),
    parent_id: Optional[int] = Query(None, description="Parent comment ID for replies"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comments for an event (top-level or replies)."""
    repo = CommentRepository(db)
    
    comments = repo.get_event_comments(event_id, parent_id)
    
    # Add likes count, replies count, and is_liked flag
    for comment in comments:
        comment.likes_count = repo.get_like_count(comment.id)
        comment.replies_count = repo.get_replies_count(comment.id)
        comment.is_liked = repo.is_liked_by_user(comment.id, current_user.id)
    
    return {
        "comments": comments,
        "total": len(comments),
        "event_id": event_id
    }


@router.post("", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new comment or reply."""
    repo = CommentRepository(db)
    
    comment_dict = comment_data.model_dump()
    comment_dict["user_id"] = current_user.id
    
    comment = repo.create(comment_dict)
    
    # Add counts and flags
    comment.likes_count = 0
    comment.replies_count = 0
    comment.is_liked = False
    
    return comment


@router.put("/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: int,
    update_data: CommentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a comment (author only)."""
    repo = CommentRepository(db)
    
    # Check if user is author
    comment = repo.get_by_id(comment_id)
    if comment.user_id != current_user.id:
        raise AuthorizationError("You can only edit your own comments")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    comment = repo.update_by_id(comment_id, update_dict)
    
    # Add counts and flags
    comment.likes_count = repo.get_like_count(comment.id)
    comment.replies_count = repo.get_replies_count(comment.id)
    comment.is_liked = repo.is_liked_by_user(comment.id, current_user.id)
    
    return comment


@router.post("/{comment_id}/like")
def toggle_comment_like(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Toggle like on a comment."""
    repo = CommentRepository(db)
    
    is_liked = repo.toggle_like(comment_id, current_user.id)
    likes_count = repo.get_like_count(comment_id)
    
    return {
        "is_liked": is_liked,
        "likes_count": likes_count
    }


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Soft delete a comment (author only)."""
    repo = CommentRepository(db)
    
    # Check if user is author
    comment = repo.get_by_id(comment_id)
    if comment.user_id != current_user.id:
        raise AuthorizationError("You can only delete your own comments")
    
    repo.delete_by_id(comment_id)
    return None
