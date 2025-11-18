"""Club life models - NORMALIZED (no JSON)"""

from sqlalchemy import Column, Integer, String, Text, Date, DateTime, ForeignKey, Boolean, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base import Base


class ClubLifePost(Base):
    __tablename__ = "club_life_posts"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    date = Column(Date, nullable=True)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Soft delete
    deleted = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("type IN ('announcement', 'activity', 'achievement', 'news', 'general')", name='ck_club_life_posts_type'),
    )
    
    # Relationships
    author = relationship("User", back_populates="club_life_posts")
    votes = relationship("ClubLifeVote", back_populates="post", cascade="all, delete-orphan")
    comments = relationship("ClubLifeComment", back_populates="post", cascade="all, delete-orphan")


class ClubLifeVote(Base):
    __tablename__ = "club_life_votes"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("club_life_posts.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    vote_type = Column(String(10), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("vote_type IN ('up', 'down')", name='ck_club_life_votes_type'),
    )
    
    # Relationships
    post = relationship("ClubLifePost", back_populates="votes")
    user = relationship("User", back_populates="club_life_votes")


class ClubLifeComment(Base):
    __tablename__ = "club_life_comments"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    post_id = Column(Integer, ForeignKey("club_life_posts.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    parent_comment_id = Column(Integer, ForeignKey("club_life_comments.id", ondelete="CASCADE"), nullable=True)
    edited = Column(Boolean, default=False, nullable=False)
    edited_at = Column(DateTime(timezone=True), nullable=True)
    
    # Soft delete
    deleted = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Relationships
    post = relationship("ClubLifePost", back_populates="comments")
    user = relationship("User", back_populates="club_life_comments")
    likes = relationship("ClubLifeCommentLike", back_populates="comment", cascade="all, delete-orphan")


class ClubLifeCommentLike(Base):
    __tablename__ = "club_life_comment_likes"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    comment_id = Column(Integer, ForeignKey("club_life_comments.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    comment = relationship("ClubLifeComment", back_populates="likes")
    user = relationship("User", foreign_keys=[user_id])
