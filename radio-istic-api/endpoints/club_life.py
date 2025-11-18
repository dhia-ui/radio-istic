"""
Club Life endpoints - NORMALIZED STRUCTURE.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from db.session import get_db
from utils.dependencies import get_current_user, require_bureau
from repository.club_life import ClubLifeRepository
from schemas.club_life import (
    PostCreate, PostUpdate, PostResponse, PostListResponse,
    VoteRequest, VoteResponse,
    CommentCreate, CommentUpdate, CommentResponse, CommentListResponse,
    ClubLifeStatsResponse
)
from models.user import User

router = APIRouter(prefix="/club-life", tags=["Club Life"])


# ========== POST ENDPOINTS ==========

@router.get("", response_model=PostListResponse)
def get_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    post_type: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all club life posts with pagination."""
    repo = ClubLifeRepository(db)
    
    skip = (page - 1) * page_size
    posts, total = repo.get_all_posts(skip=skip, limit=page_size, post_type=post_type)
    
    # Enrich each post with vote counts, user vote, and comment count
    enriched_posts = []
    for post in posts:
        vote_counts = repo.get_vote_counts(post.id)
        user_vote = repo.get_user_vote(post.id, current_user.id)
        comments = repo.get_post_comments(post.id)
        
        post_dict = {
            **post.__dict__,
            "vote_counts": vote_counts,
            "user_vote": user_vote,
            "comment_count": len(comments)
        }
        enriched_posts.append(post_dict)
    
    return {
        "posts": enriched_posts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific post by ID."""
    repo = ClubLifeRepository(db)
    
    post = repo.get_post_by_id(post_id)
    vote_counts = repo.get_vote_counts(post.id)
    user_vote = repo.get_user_vote(post.id, current_user.id)
    comments = repo.get_post_comments(post.id)
    
    return {
        **post.__dict__,
        "vote_counts": vote_counts,
        "user_vote": user_vote,
        "comment_count": len(comments)
    }


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post(
    post_data: PostCreate,
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Create a new club life post (bureau only)."""
    repo = ClubLifeRepository(db)
    
    post_dict = post_data.model_dump()
    post_dict["author_id"] = current_user.id
    
    post = repo.create_post(post_dict)
    
    return {
        **post.__dict__,
        "vote_counts": {"up": 0, "down": 0},
        "user_vote": None,
        "comment_count": 0
    }


@router.put("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    update_data: PostUpdate,
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Update a post (bureau only)."""
    repo = ClubLifeRepository(db)
    
    # Check if user is author or bureau
    post = repo.get_post_by_id(post_id)
    if post.author_id != current_user.id and not current_user.is_bureau:
        from exceptions.handlers import AuthorizationError
        raise AuthorizationError("You don't have permission to update this post")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    post = repo.update_post(post_id, update_dict)
    
    vote_counts = repo.get_vote_counts(post.id)
    user_vote = repo.get_user_vote(post.id, current_user.id)
    comments = repo.get_post_comments(post.id)
    
    return {
        **post.__dict__,
        "vote_counts": vote_counts,
        "user_vote": user_vote,
        "comment_count": len(comments)
    }


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(
    post_id: int,
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Soft delete a post (bureau only)."""
    repo = ClubLifeRepository(db)
    
    # Check if user is author or bureau
    post = repo.get_post_by_id(post_id)
    if post.author_id != current_user.id and not current_user.is_bureau:
        from exceptions.handlers import AuthorizationError
        raise AuthorizationError("You don't have permission to delete this post")
    
    repo.delete_post(post_id)
    return None


# ========== VOTE ENDPOINTS ==========

@router.post("/{post_id}/vote", response_model=VoteResponse)
def toggle_vote(
    post_id: int,
    vote_data: VoteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Toggle vote on a post (up or down)."""
    repo = ClubLifeRepository(db)
    
    repo.toggle_vote(post_id, current_user.id, vote_data.vote_type)
    
    # Get updated vote info
    vote_counts = repo.get_vote_counts(post_id)
    user_vote = repo.get_user_vote(post_id, current_user.id)
    
    return {
        "post_id": post_id,
        "user_vote": user_vote,
        "vote_counts": vote_counts
    }


# ========== COMMENT ENDPOINTS ==========

@router.get("/{post_id}/comments", response_model=CommentListResponse)
def get_comments(
    post_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all comments for a post."""
    repo = ClubLifeRepository(db)
    
    comments = repo.get_post_comments(post_id)
    
    # Enrich comments with like count and user like status
    enriched_comments = []
    for comment in comments:
        like_count = repo.get_comment_like_count(comment.id)
        
        comment_dict = {
            **comment.__dict__,
            "like_count": like_count,
            "is_liked": False  # TODO: Check if current user liked
        }
        enriched_comments.append(comment_dict)
    
    return {
        "comments": enriched_comments,
        "total": len(enriched_comments)
    }


@router.post("/{post_id}/comments", response_model=CommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    post_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new comment on a post."""
    repo = ClubLifeRepository(db)
    
    comment_dict = comment_data.model_dump()
    comment_dict["post_id"] = post_id
    comment_dict["user_id"] = current_user.id
    
    comment = repo.create_comment(comment_dict)
    
    return {
        **comment.__dict__,
        "like_count": 0,
        "is_liked": False
    }


@router.put("/comments/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: int,
    update_data: CommentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a comment (author only)."""
    repo = ClubLifeRepository(db)
    
    # Get comment to check ownership
    comment = repo.db.query(repo.db.query(repo.ClubLifeComment).filter(
        repo.ClubLifeComment.id == comment_id
    ).first())
    
    if not comment or comment.user_id != current_user.id:
        from exceptions.handlers import AuthorizationError
        raise AuthorizationError("You don't have permission to update this comment")
    
    comment = repo.update_comment(comment_id, update_data.content)
    like_count = repo.get_comment_like_count(comment.id)
    
    return {
        **comment.__dict__,
        "like_count": like_count,
        "is_liked": False
    }


@router.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a comment (author only)."""
    repo = ClubLifeRepository(db)
    
    # Get comment to check ownership
    from models.club_life import ClubLifeComment
    comment = db.query(ClubLifeComment).filter(
        ClubLifeComment.id == comment_id,
        ClubLifeComment.deleted == False
    ).first()
    
    if not comment or comment.user_id != current_user.id:
        from exceptions.handlers import AuthorizationError
        raise AuthorizationError("You don't have permission to delete this comment")
    
    repo.delete_comment(comment_id)
    return None


@router.post("/comments/{comment_id}/like", status_code=status.HTTP_200_OK)
def toggle_comment_like(
    comment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Toggle like on a comment."""
    repo = ClubLifeRepository(db)
    
    is_liked = repo.toggle_comment_like(comment_id, current_user.id)
    like_count = repo.get_comment_like_count(comment_id)
    
    return {
        "comment_id": comment_id,
        "is_liked": is_liked,
        "like_count": like_count
    }


# ========== STATS ENDPOINT ==========

@router.get("/stats", response_model=ClubLifeStatsResponse)
def get_stats(
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Get club life statistics (bureau only)."""
    repo = ClubLifeRepository(db)
    return repo.get_stats()
