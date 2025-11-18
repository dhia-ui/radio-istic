"""User model - NO ENUMS, VARCHAR with CHECK constraints"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from db.base import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)  # Bcrypt hashed
    phone = Column(String(20), nullable=True)
    field = Column(String(50), nullable=False, default='GLSI')
    year = Column(Integer, nullable=False)  # 1, 2, or 3
    motivation = Column(Text, nullable=True)
    projects = Column(Text, nullable=True)  # Store as JSON string
    skills = Column(Text, nullable=True)    # Store as JSON string
    avatar = Column(String(500), nullable=True, default=None)
    
    # Role & Status
    role = Column(String(20), default='member', nullable=False)
    is_bureau = Column(Boolean, default=False, nullable=False)
    points = Column(Integer, default=0, nullable=False)
    status = Column(String(20), default='active', nullable=False)
    
    # Soft delete
    deleted = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("role IN ('admin', 'president', 'vice-president', 'events-organizer', 'media-responsable', 'sponsor-manager', 'member')", name='ck_users_role'),
        CheckConstraint("status IN ('pending', 'active', 'suspended', 'inactive')", name='ck_users_status'),
        CheckConstraint("field IN ('GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT')", name='ck_users_field'),
    )
    
    # Relationships
    organized_events = relationship("Event", back_populates="organizer", foreign_keys="Event.organizer_id")
    event_participations = relationship("EventParticipant", back_populates="user")
    sent_messages = relationship("Message", back_populates="sender", foreign_keys="Message.sender_id")
    comments = relationship("Comment", back_populates="user")
    club_life_posts = relationship("ClubLifePost", back_populates="author")
    club_life_votes = relationship("ClubLifeVote", back_populates="user")
    club_life_comments = relationship("ClubLifeComment", back_populates="user")
