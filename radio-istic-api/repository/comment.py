"""
Comment repository for database operations.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from models.comment import Comment, CommentLike
from exceptions.handlers import NoDataFound, UniqueViolation, DatabaseError


class CommentRepository:
    """Repository for Comment model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, comment_data: Dict[str, Any]) -> Comment:
        """Create a new comment."""
        try:
            comment = Comment(**comment_data)
            self.db.add(comment)
            self.db.commit()
            self.db.refresh(comment)
            return comment
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create comment: {str(e)}")
    
    def get_by_id(self, comment_id: int) -> Comment:
        """Get comment by ID."""
        comment = self.db.query(Comment).filter(
            Comment.id == comment_id,
            Comment.deleted == False
        ).first()
        
        if not comment:
            raise NoDataFound(f"Comment with id {comment_id} not found")
        
        return comment
    
    def get_event_comments(
        self,
        event_id: int,
        parent_id: Optional[int] = None
    ) -> List[Comment]:
        """Get comments for an event (top-level or replies)."""
        query = self.db.query(Comment).filter(
            Comment.event_id == event_id,
            Comment.deleted == False
        )
        
        if parent_id is None:
            # Get top-level comments only
            query = query.filter(Comment.parent_comment_id.is_(None))
        else:
            # Get replies to a specific comment
            query = query.filter(Comment.parent_comment_id == parent_id)
        
        return query.order_by(Comment.created_at.desc()).all()
    
    def update_by_id(self, comment_id: int, update_data: Dict[str, Any]) -> Comment:
        """Update comment by ID."""
        try:
            comment = self.get_by_id(comment_id)
            
            for key, value in update_data.items():
                if hasattr(comment, key) and value is not None:
                    setattr(comment, key, value)
            
            # Mark as edited
            comment.edited = True
            comment.edited_at = func.now()
            
            self.db.commit()
            self.db.refresh(comment)
            return comment
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update comment: {str(e)}")
    
    def delete_by_id(self, comment_id: int) -> bool:
        """Soft delete comment by ID."""
        try:
            comment = self.get_by_id(comment_id)
            comment.deleted = True
            
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete comment: {str(e)}")
    
    def toggle_like(self, comment_id: int, user_id: int) -> bool:
        """Toggle like on a comment. Returns True if liked, False if unliked."""
        try:
            # Check if already liked
            existing = self.db.query(CommentLike).filter(
                CommentLike.comment_id == comment_id,
                CommentLike.user_id == user_id
            ).first()
            
            if existing:
                # Unlike
                self.db.delete(existing)
                self.db.commit()
                return False
            else:
                # Like
                like = CommentLike(
                    comment_id=comment_id,
                    user_id=user_id
                )
                self.db.add(like)
                self.db.commit()
                return True
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to toggle like: {str(e)}")
    
    def get_like_count(self, comment_id: int) -> int:
        """Get number of likes for a comment."""
        return self.db.query(func.count(CommentLike.id)).filter(
            CommentLike.comment_id == comment_id
        ).scalar() or 0
    
    def is_liked_by_user(self, comment_id: int, user_id: int) -> bool:
        """Check if a comment is liked by a user."""
        result = self.db.query(CommentLike).filter(
            CommentLike.comment_id == comment_id,
            CommentLike.user_id == user_id
        ).first()
        
        return result is not None
    
    def get_replies_count(self, comment_id: int) -> int:
        """Get number of replies for a comment."""
        return self.db.query(func.count(Comment.id)).filter(
            Comment.parent_comment_id == comment_id,
            Comment.deleted == False
        ).scalar() or 0
