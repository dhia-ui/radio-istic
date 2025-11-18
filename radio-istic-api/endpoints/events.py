"""
Events endpoints.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from db.session import get_db
from utils.dependencies import get_current_user, require_roles
from repository.event import EventRepository
from schemas.event import (
    EventCreate, EventUpdate, EventResponse, EventDetailResponse,
    EventListResponse, EventRegistration, EventStatsResponse
)
from models.user import User
# Event types now use strings instead of ENUM

router = APIRouter(prefix="/events", tags=["Events"])


@router.get("", response_model=EventListResponse)
def get_events(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    status: Optional[str] = None,
    upcoming: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of events with filtering and pagination."""
    repo = EventRepository(db)
    
    skip = (page - 1) * page_size
    events, total = repo.get_filtered(
        skip=skip,
        limit=page_size,
        category=category,
        status=status,
        upcoming=upcoming,
        search=search
    )
    
    # Add participant count to each event
    for event in events:
        event.participant_count = len(event.participants)
    
    return {
        "events": events,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/stats", response_model=EventStatsResponse)
def get_event_stats(
    current_user: User = Depends(require_roles(['admin', 'events-organizer'])),
    db: Session = Depends(get_db)
):
    """Get event statistics."""
    repo = EventRepository(db)
    return repo.get_stats()


@router.get("/{event_id}", response_model=EventDetailResponse)
def get_event_by_id(
    event_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get event by ID with participants."""
    repo = EventRepository(db)
    event = repo.get_by_id(event_id)
    
    # Get participants
    participants = repo.get_participants(event_id)
    
    return {
        **event.__dict__,
        "participant_count": len(participants),
        "participants": [
            {
                "id": p.user.id,
                "first_name": p.user.first_name,
                "last_name": p.user.last_name,
                "email": p.user.email,
                "avatar": p.user.avatar,
                "registered_at": p.registered_at,
                "is_waitlist": p.is_waitlist
            }
            for p in participants
        ]
    }


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    event_data: EventCreate,
    current_user: User = Depends(require_roles(['admin', 'events-organizer'])),
    db: Session = Depends(get_db)
):
    """Create a new event (admin or events organizer only)."""
    repo = EventRepository(db)
    
    event_dict = event_data.model_dump()
    event_dict["organizer_id"] = current_user.id
    event_dict["status"] = 'draft'  # New events start as draft
    
    event = repo.create(event_dict)
    event.participant_count = 0
    return event


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    update_data: EventUpdate,
    current_user: User = Depends(require_roles(['admin', 'events-organizer'])),
    db: Session = Depends(get_db)
):
    """Update event (admin or events organizer only)."""
    repo = EventRepository(db)
    
    # Check if user is organizer or admin
    event = repo.get_by_id(event_id)
    if event.organizer_id != current_user.id and current_user.role != 'admin':
        from exceptions.handlers import AuthorizationError
        raise AuthorizationError("You don't have permission to update this event")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    event = repo.update_by_id(event_id, update_dict)
    event.participant_count = len(event.participants)
    return event


@router.post("/{event_id}/register", status_code=status.HTTP_201_CREATED)
def register_for_event(
    event_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Register current user for an event."""
    repo = EventRepository(db)
    participant = repo.register_user(event_id, current_user.id)
    
    return {
        "message": "Successfully registered for event",
        "is_waitlist": participant.is_waitlist
    }


@router.delete("/{event_id}/register", status_code=status.HTTP_204_NO_CONTENT)
def unregister_from_event(
    event_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Unregister current user from an event."""
    repo = EventRepository(db)
    repo.unregister_user(event_id, current_user.id)
    return None


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(
    event_id: int,
    current_user: User = Depends(require_roles(['admin', 'events-organizer'])),
    db: Session = Depends(get_db)
):
    """Soft delete event (admin or events organizer only)."""
    repo = EventRepository(db)
    
    # Check if user is organizer or admin
    event = repo.get_by_id(event_id)
    if event.organizer_id != current_user.id and current_user.role != 'admin':
        from exceptions.handlers import AuthorizationError
        raise AuthorizationError("You don't have permission to delete this event")
    
    repo.delete_by_id(event_id)
    return None
