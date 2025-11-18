"""
Event repository for database operations.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from models.event import Event, EventParticipant
from exceptions.handlers import NoDataFound, UniqueViolation, DatabaseError


class EventRepository:
    """Repository for Event model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, event_data: Dict[str, Any]) -> Event:
        """Create a new event."""
        try:
            event = Event(**event_data)
            self.db.add(event)
            self.db.commit()
            self.db.refresh(event)
            return event
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create event: {str(e)}")
    
    def get_by_id(self, event_id: int) -> Event:
        """Get event by ID."""
        event = self.db.query(Event).filter(
            Event.id == event_id,
            Event.deleted == False
        ).first()
        
        if not event:
            raise NoDataFound(f"Event with id {event_id} not found")
        
        return event
    
    def get_filtered(
        self,
        skip: int = 0,
        limit: int = 100,
        category: Optional[str] = None,
        status: Optional[str] = None,
        organizer_id: Optional[int] = None,
        search: Optional[str] = None,
        upcoming: Optional[bool] = None
    ) -> tuple[List[Event], int]:
        """Get filtered list of events with pagination."""
        query = self.db.query(Event).filter(Event.deleted == False)
        
        if category:
            query = query.filter(Event.category == category)
        
        if status:
            query = query.filter(Event.status == status)
        
        if organizer_id:
            query = query.filter(Event.organizer_id == organizer_id)
        
        if search:
            search_filter = or_(
                Event.title.ilike(f"%{search}%"),
                Event.description.ilike(f"%{search}%"),
                Event.location.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        if upcoming:
            query = query.filter(Event.start_date >= datetime.utcnow())
        
        total = query.count()
        events = query.order_by(Event.start_date.desc()).offset(skip).limit(limit).all()
        
        return events, total
    
    def update_by_id(self, event_id: int, update_data: Dict[str, Any]) -> Event:
        """Update event by ID."""
        try:
            event = self.get_by_id(event_id)
            
            for key, value in update_data.items():
                if hasattr(event, key) and value is not None:
                    setattr(event, key, value)
            
            self.db.commit()
            self.db.refresh(event)
            return event
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update event: {str(e)}")
    
    def delete_by_id(self, event_id: int) -> bool:
        """Soft delete event by ID."""
        try:
            event = self.get_by_id(event_id)
            event.deleted = True
            
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete event: {str(e)}")
    
    def register_user(self, event_id: int, user_id: int) -> EventParticipant:
        """Register a user for an event."""
        try:
            event = self.get_by_id(event_id)
            
            # Check if already registered
            existing = self.db.query(EventParticipant).filter(
                EventParticipant.event_id == event_id,
                EventParticipant.user_id == user_id
            ).first()
            
            if existing:
                raise UniqueViolation(f"User {user_id} is already registered for event {event_id}")
            
            # Check capacity
            current_count = self.db.query(func.count(EventParticipant.id)).filter(
                EventParticipant.event_id == event_id,
                EventParticipant.is_waitlist == False
            ).scalar()
            
            is_waitlist = False
            if event.capacity and current_count >= event.capacity:
                is_waitlist = True
            
            participant = EventParticipant(
                event_id=event_id,
                user_id=user_id,
                is_waitlist=is_waitlist
            )
            
            self.db.add(participant)
            self.db.commit()
            self.db.refresh(participant)
            return participant
        except (NoDataFound, UniqueViolation):
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to register user: {str(e)}")
    
    def unregister_user(self, event_id: int, user_id: int) -> bool:
        """Unregister a user from an event."""
        try:
            participant = self.db.query(EventParticipant).filter(
                EventParticipant.event_id == event_id,
                EventParticipant.user_id == user_id
            ).first()
            
            if not participant:
                raise NoDataFound(f"User {user_id} is not registered for event {event_id}")
            
            self.db.delete(participant)
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to unregister user: {str(e)}")
    
    def get_participants(self, event_id: int) -> List[EventParticipant]:
        """Get all participants for an event."""
        return self.db.query(EventParticipant).filter(
            EventParticipant.event_id == event_id
        ).order_by(EventParticipant.registered_at).all()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get event statistics."""
        total = self.db.query(func.count(Event.id)).filter(Event.deleted == False).scalar()
        
        upcoming = self.db.query(func.count(Event.id)).filter(
            Event.deleted == False,
            Event.start_date >= datetime.utcnow(),
            Event.status.in_(['published', 'ongoing'])
        ).scalar()
        
        ongoing = self.db.query(func.count(Event.id)).filter(
            Event.deleted == False,
            Event.status == 'ongoing'
        ).scalar()
        
        completed = self.db.query(func.count(Event.id)).filter(
            Event.deleted == False,
            Event.status == 'completed'
        ).scalar()
        
        cancelled = self.db.query(func.count(Event.id)).filter(
            Event.deleted == False,
            Event.status == 'cancelled'
        ).scalar()
        
        # Count by category
        categories = ['Sport', 'Podcast', 'Social Events', 'Voyage', 'Social', 'Training', 'Other']
        by_category = {}
        for category in categories:
            count = self.db.query(func.count(Event.id)).filter(
                Event.deleted == False,
                Event.category == category
            ).scalar()
            by_category[category] = count
        
        # Total participants
        total_participants = self.db.query(func.count(EventParticipant.id)).scalar()
        
        # Average participants per event
        avg_participants = total_participants / total if total > 0 else 0
        
        return {
            "total_events": total,
            "upcoming_events": upcoming,
            "ongoing_events": ongoing,
            "completed_events": completed,
            "cancelled_events": cancelled,
            "events_by_category": by_category,
            "total_participants": total_participants,
            "average_participants_per_event": round(avg_participants, 2)
        }
