"""
Club Life repository for database operations - NORMALIZED STRUCTURE.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_
from models.club_life import ClubLifePost, ClubLifeVote, ClubLifeComment, ClubLifeCommentLike
from models.user import User
from exceptions.handlers import NoDataFound, DatabaseError


class ClubLifeRepository:
    """Repository for ClubLife model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    # ========== POST OPERATIONS ==========
    
    def create_post(self, post_data: Dict[str, Any]) -> ClubLifePost:
        """Create a new club life post."""
        try:
            post = ClubLifePost(**post_data)
            self.db.add(post)
            self.db.commit()
            self.db.refresh(post)
            return post
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create post: {str(e)}")
    
    def get_post_by_id(self, post_id: int) -> ClubLifePost:
        """Get post by ID."""
        post = self.db.query(ClubLifePost).filter(
            ClubLifePost.id == post_id,
            ClubLifePost.deleted == False
        ).first()
        
        if not post:
            raise NoDataFound(f"Post with id {post_id} not found")
        
        return post
    
    def get_all_posts(self, skip: int = 0, limit: int = 100, post_type: Optional[str] = None) -> tuple[List[ClubLifePost], int]:
        """Get all posts with pagination and optional type filter."""
        query = self.db.query(ClubLifePost).filter(ClubLifePost.deleted == False)
        
        if post_type:
            query = query.filter(ClubLifePost.type == post_type)
        
        total = query.count()
        posts = query.order_by(ClubLifePost.created_at.desc()).offset(skip).limit(limit).all()
        
        return posts, total
    
    def update_post(self, post_id: int, update_data: Dict[str, Any]) -> ClubLifePost:
        """Update post by ID."""
        try:
            post = self.get_post_by_id(post_id)
            
            for key, value in update_data.items():
                if hasattr(post, key) and value is not None:
                    setattr(post, key, value)
            
            post.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(post)
            return post
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update post: {str(e)}")
    
    def delete_post(self, post_id: int) -> bool:
        """Soft delete post by ID."""
        try:
            post = self.get_post_by_id(post_id)
            post.deleted = True
            post.updated_at = datetime.utcnow()
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete post: {str(e)}")
    
    # ========== VOTE OPERATIONS ==========
    
    def toggle_vote(self, post_id: int, user_id: int, vote_type: str) -> ClubLifeVote:
        """Toggle vote on a post. If same vote exists, remove it. If different, update it."""
        try:
            # Validate post exists
            self.get_post_by_id(post_id)
            
            # Check existing vote
            existing_vote = self.db.query(ClubLifeVote).filter(
                ClubLifeVote.post_id == post_id,
                ClubLifeVote.user_id == user_id
            ).first()
            
            if existing_vote:
                if existing_vote.vote_type == vote_type:
                    # Same vote - remove it
                    self.db.delete(existing_vote)
                    self.db.commit()
                    return None
                else:
                    # Different vote - update it
                    existing_vote.vote_type = vote_type
                    existing_vote.updated_at = datetime.utcnow()
                    self.db.commit()
                    self.db.refresh(existing_vote)
                    return existing_vote
            else:
                # New vote
                vote = ClubLifeVote(
                    post_id=post_id,
                    user_id=user_id,
                    vote_type=vote_type
                )
                self.db.add(vote)
                self.db.commit()
                self.db.refresh(vote)
                return vote
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to toggle vote: {str(e)}")
    
    def get_vote_counts(self, post_id: int) -> Dict[str, int]:
        """Get vote counts for a post."""
        votes = self.db.query(
            ClubLifeVote.vote_type,
            func.count(ClubLifeVote.id)
        ).filter(
            ClubLifeVote.post_id == post_id
        ).group_by(ClubLifeVote.vote_type).all()
        
        counts = {'up': 0, 'down': 0}
        for vote_type, count in votes:
            counts[vote_type] = count
        
        return counts
    
    def get_user_vote(self, post_id: int, user_id: int) -> Optional[str]:
        """Get user's vote on a post."""
        vote = self.db.query(ClubLifeVote).filter(
            ClubLifeVote.post_id == post_id,
            ClubLifeVote.user_id == user_id
        ).first()
        
        return vote.vote_type if vote else None
    
    # ========== COMMENT OPERATIONS ==========
    
    def create_comment(self, comment_data: Dict[str, Any]) -> ClubLifeComment:
        """Create a new comment on a post."""
        try:
            # Validate post exists
            self.get_post_by_id(comment_data['post_id'])
            
            comment = ClubLifeComment(**comment_data)
            self.db.add(comment)
            self.db.commit()
            self.db.refresh(comment)
            return comment
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create comment: {str(e)}")
    
    def get_post_comments(self, post_id: int) -> List[ClubLifeComment]:
        """Get all comments for a post."""
        return self.db.query(ClubLifeComment).filter(
            ClubLifeComment.post_id == post_id,
            ClubLifeComment.deleted == False
        ).order_by(ClubLifeComment.created_at.asc()).all()
    
    def update_comment(self, comment_id: int, content: str) -> ClubLifeComment:
        """Update comment content."""
        try:
            comment = self.db.query(ClubLifeComment).filter(
                ClubLifeComment.id == comment_id,
                ClubLifeComment.deleted == False
            ).first()
            
            if not comment:
                raise NoDataFound(f"Comment with id {comment_id} not found")
            
            comment.content = content
            comment.edited = True
            comment.edited_at = datetime.utcnow()
            comment.updated_at = datetime.utcnow()
            
            self.db.commit()
            self.db.refresh(comment)
            return comment
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update comment: {str(e)}")
    
    def delete_comment(self, comment_id: int) -> bool:
        """Soft delete comment."""
        try:
            comment = self.db.query(ClubLifeComment).filter(
                ClubLifeComment.id == comment_id,
                ClubLifeComment.deleted == False
            ).first()
            
            if not comment:
                raise NoDataFound(f"Comment with id {comment_id} not found")
            
            comment.deleted = True
            comment.updated_at = datetime.utcnow()
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete comment: {str(e)}")
    
    # ========== COMMENT LIKE OPERATIONS ==========
    
    def toggle_comment_like(self, comment_id: int, user_id: int) -> bool:
        """Toggle like on a comment. Returns True if liked, False if unliked."""
        try:
            existing_like = self.db.query(ClubLifeCommentLike).filter(
                ClubLifeCommentLike.comment_id == comment_id,
                ClubLifeCommentLike.user_id == user_id
            ).first()
            
            if existing_like:
                # Unlike
                self.db.delete(existing_like)
                self.db.commit()
                return False
            else:
                # Like
                like = ClubLifeCommentLike(
                    comment_id=comment_id,
                    user_id=user_id
                )
                self.db.add(like)
                self.db.commit()
                return True
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to toggle comment like: {str(e)}")
    
    def get_comment_like_count(self, comment_id: int) -> int:
        """Get number of likes on a comment."""
        return self.db.query(func.count(ClubLifeCommentLike.id)).filter(
            ClubLifeCommentLike.comment_id == comment_id
        ).scalar() or 0
    
    # ========== STATS ==========
    
    def get_stats(self) -> Dict[str, Any]:
        """Get club life statistics."""
        total_posts = self.db.query(func.count(ClubLifePost.id)).filter(
            ClubLifePost.deleted == False
        ).scalar()
        
        total_votes = self.db.query(func.count(ClubLifeVote.id)).scalar()
        total_comments = self.db.query(func.count(ClubLifeComment.id)).filter(
            ClubLifeComment.deleted == False
        ).scalar()
        
        # Posts by type
        by_type = {}
        types = ['announcement', 'activity', 'achievement', 'news', 'general']
        for post_type in types:
            count = self.db.query(func.count(ClubLifePost.id)).filter(
                ClubLifePost.deleted == False,
                ClubLifePost.type == post_type
            ).scalar()
            by_type[post_type] = count
        
        return {
            "total_posts": total_posts,
            "total_votes": total_votes,
            "total_comments": total_comments,
            "posts_by_type": by_type
        }
