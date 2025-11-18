"""
Event schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List, Literal
from pydantic import BaseModel, Field

# Type aliases for string literals
EventCategory = Literal['Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training', 'Other']
EventStatus = Literal['draft', 'published', 'ongoing', 'completed', 'cancelled']


class EventBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    category: EventCategory
    start_date: datetime
    end_date: Optional[datetime] = None
    location: Optional[str] = Field(None, max_length=200)
    capacity: Optional[int] = Field(None, ge=0)
    price: float = Field(0.0, ge=0)
    image: Optional[str] = None
    requires_registration: bool = True


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    category: Optional[EventCategory] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    location: Optional[str] = Field(None, max_length=200)
    capacity: Optional[int] = Field(None, ge=0)
    price: Optional[float] = Field(None, ge=0)
    image: Optional[str] = None
    requires_registration: Optional[bool] = None
    status: Optional[EventStatus] = None


class EventParticipantResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: str
    avatar: Optional[str] = None
    registered_at: datetime
    is_waitlist: bool
    
    class Config:
        from_attributes = True


class EventResponse(EventBase):
    id: int
    status: EventStatus
    organizer_id: int
    created_at: datetime
    updated_at: datetime
    participant_count: int = 0
    
    class Config:
        from_attributes = True


class EventDetailResponse(EventResponse):
    participants: List[EventParticipantResponse] = []


class EventListResponse(BaseModel):
    events: List[EventResponse]
    total: int
    page: int
    page_size: int


class EventRegistration(BaseModel):
    event_id: int
    user_id: Optional[int] = None  # Optional, can use current_user


class EventStatsResponse(BaseModel):
    total_events: int
    upcoming_events: int
    ongoing_events: int
    completed_events: int
    cancelled_events: int
    events_by_category: dict
    total_participants: int
    average_participants_per_event: float
