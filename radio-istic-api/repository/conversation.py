"""
Conversation repository for database operations.
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from models.conversation import Conversation, ConversationParticipant
from models.user import User
from exceptions.handlers import NoDataFound, DatabaseError


class ConversationRepository:
    """Repository for Conversation model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, conversation_data: Dict[str, Any], participant_ids: List[int]) -> Conversation:
        """Create a new conversation with participants."""
        try:
            conversation = Conversation(**{k: v for k, v in conversation_data.items() if k != 'participant_ids'})
            self.db.add(conversation)
            self.db.flush()
            
            # Add participants
            for user_id in participant_ids:
                participant = ConversationParticipant(
                    conversation_id=conversation.id,
                    user_id=user_id
                )
                self.db.add(participant)
            
            self.db.commit()
            self.db.refresh(conversation)
            return conversation
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create conversation: {str(e)}")
    
    def get_by_id(self, conversation_id: int) -> Conversation:
        """Get conversation by ID."""
        conversation = self.db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.deleted == False
        ).first()
        
        if not conversation:
            raise NoDataFound(f"Conversation with id {conversation_id} not found")
        
        return conversation
    
    def get_user_conversations(self, user_id: int) -> List[Conversation]:
        """Get all conversations for a user."""
        return self.db.query(Conversation).join(
            ConversationParticipant
        ).filter(
            ConversationParticipant.user_id == user_id,
            ConversationParticipant.left_at.is_(None),
            Conversation.deleted == False
        ).order_by(Conversation.last_message_timestamp.desc()).all()
    
    def update_by_id(self, conversation_id: int, update_data: Dict[str, Any]) -> Conversation:
        """Update conversation by ID."""
        try:
            conversation = self.get_by_id(conversation_id)
            
            # Handle participant updates separately
            if 'participant_ids' in update_data:
                participant_ids = update_data.pop('participant_ids')
                
                # Mark existing participants as left
                existing_participants = self.db.query(ConversationParticipant).filter(
                    ConversationParticipant.conversation_id == conversation_id,
                    ConversationParticipant.left_at.is_(None)
                ).all()
                
                from datetime import datetime
                for participant in existing_participants:
                    participant.left_at = datetime.utcnow()
                
                # Add new participants
                for user_id in participant_ids:
                    participant = ConversationParticipant(
                        conversation_id=conversation_id,
                        user_id=user_id
                    )
                    self.db.add(participant)
            
            # Update other fields
            for key, value in update_data.items():
                if hasattr(conversation, key) and value is not None:
                    setattr(conversation, key, value)
            
            self.db.commit()
            self.db.refresh(conversation)
            return conversation
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update conversation: {str(e)}")
    
    def delete_by_id(self, conversation_id: int) -> bool:
        """Soft delete conversation by ID."""
        try:
            conversation = self.get_by_id(conversation_id)
            conversation.deleted = True
            
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete conversation: {str(e)}")
    
    def is_participant(self, conversation_id: int, user_id: int) -> bool:
        """Check if user is a participant in conversation."""
        result = self.db.query(ConversationParticipant).filter(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user_id,
            ConversationParticipant.left_at.is_(None)
        ).first()
        
        return result is not None
