"""
Message repository for database operations.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from models.message import Message
from models.conversation import ConversationParticipant
from models.conversation import Conversation
from exceptions.handlers import NoDataFound, DatabaseError
from datetime import datetime


class MessageRepository:
    """Repository for Message model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, message_data: Dict[str, Any]) -> Message:
        """Create a new message."""
        try:
            message = Message(**message_data)
            self.db.add(message)
            self.db.flush()
            
            # Update conversation last_message_timestamp
            conversation = self.db.query(Conversation).filter(
                Conversation.id == message.conversation_id
            ).first()
            
            if conversation:
                conversation.last_message_timestamp = message.created_at
            
            self.db.commit()
            self.db.refresh(message)
            return message
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create message: {str(e)}")
    
    def get_by_id(self, message_id: int) -> Message:
        """Get message by ID."""
        message = self.db.query(Message).filter(
            Message.id == message_id,
            Message.deleted == False
        ).first()
        
        if not message:
            raise NoDataFound(f"Message with id {message_id} not found")
        
        return message
    
    def get_conversation_messages(
        self,
        conversation_id: int,
        skip: int = 0,
        limit: int = 50
    ) -> tuple[List[Message], int]:
        """Get messages for a conversation with pagination."""
        query = self.db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.deleted == False
        )
        
        total = query.count()
        messages = query.order_by(Message.created_at.desc()).offset(skip).limit(limit).all()
        
        return messages, total
    
    def update_by_id(self, message_id: int, update_data: Dict[str, Any]) -> Message:
        """Update message by ID."""
        try:
            message = self.get_by_id(message_id)
            
            for key, value in update_data.items():
                if hasattr(message, key) and value is not None:
                    setattr(message, key, value)
            
            self.db.commit()
            self.db.refresh(message)
            return message
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update message: {str(e)}")
    
    def delete_by_id(self, message_id: int) -> bool:
        """Soft delete message by ID."""
        try:
            message = self.get_by_id(message_id)
            message.deleted = True
            
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete message: {str(e)}")
    
    def mark_as_read(self, conversation_id: int, user_id: int):
        """Mark all messages in conversation as read by updating last_read_at."""
        try:
            from datetime import datetime
            participant = self.db.query(ConversationParticipant).filter(
                ConversationParticipant.conversation_id == conversation_id,
                ConversationParticipant.user_id == user_id,
                ConversationParticipant.left_at.is_(None)
            ).first()
            
            if participant:
                participant.last_read_at = datetime.utcnow()
                self.db.commit()
                self.db.refresh(participant)
                return participant
            
            return None
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to mark messages as read: {str(e)}")
    
    def get_unread_count(self, conversation_id: int, user_id: int) -> int:
        """Get count of unread messages in a conversation for a user."""
        # Get participant's last_read_at
        participant = self.db.query(ConversationParticipant).filter(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user_id,
            ConversationParticipant.left_at.is_(None)
        ).first()
        
        if not participant:
            return 0
        
        # Count messages after last_read_at
        query = self.db.query(Message).filter(
            Message.conversation_id == conversation_id,
            Message.sender_id != user_id,
            Message.deleted == False
        )
        
        if participant.last_read_at:
            query = query.filter(Message.created_at > participant.last_read_at)
        
        return query.count()
