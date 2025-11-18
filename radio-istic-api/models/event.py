"""Event models - NO ENUMS, VARCHAR with CHECK constraints"""

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from db.base import Base


class Event(Base):
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=True)
    location = Column(String(255), nullable=False)
    capacity = Column(Integer, nullable=True)
    price = Column(Float, default=0.0, nullable=False)
    image = Column(String(500), nullable=True)
    requires_registration = Column(Boolean, default=True, nullable=False)
    status = Column(String(20), default='draft', nullable=False)
    
    # Foreign Keys
    organizer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    
    # Soft delete
    deleted = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Constraints
    __table_args__ = (
        CheckConstraint("category IN ('Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training', 'Other')", name='ck_events_category'),
        CheckConstraint("status IN ('draft', 'published', 'ongoing', 'completed', 'cancelled')", name='ck_events_status'),
    )
    
    # Relationships
    organizer = relationship("User", back_populates="organized_events", foreign_keys=[organizer_id])
    participants = relationship("EventParticipant", back_populates="event", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="event", cascade="all, delete-orphan")


class EventParticipant(Base):
    __tablename__ = "event_participants"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    is_waitlist = Column(Boolean, default=False, nullable=False)
    registered_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    deleted = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
    
    # Relationships
    event = relationship("Event", back_populates="participants")
    user = relationship("User", back_populates="event_participations")
