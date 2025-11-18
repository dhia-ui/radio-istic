"""
Chat endpoints (Conversations & Messages).
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from db.session import get_db
from utils.dependencies import get_current_user
from repository.conversation import ConversationRepository
from repository.message import MessageRepository
from schemas.conversation import (
    ConversationCreate, ConversationUpdate, ConversationResponse,
    ConversationListResponse
)
from schemas.message import (
    MessageCreate, MessageUpdate, MessageResponse, 
    MessageListResponse, MessageReadUpdate
)
from models.user import User
from exceptions.handlers import AuthorizationError

router = APIRouter(prefix="/chat", tags=["Chat"])


# Conversation endpoints

@router.get("/conversations", response_model=ConversationListResponse)
def get_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all conversations for current user."""
    repo = ConversationRepository(db)
    message_repo = MessageRepository(db)
    
    conversations = repo.get_user_conversations(current_user.id)
    
    # Add unread count to each conversation
    for conversation in conversations:
        conversation.unread_count = message_repo.get_unread_count(
            conversation.id,
            current_user.id
        )
    
    return {
        "conversations": conversations,
        "total": len(conversations)
    }


@router.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
def create_conversation(
    conversation_data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new conversation."""
    repo = ConversationRepository(db)
    
    # Ensure current user is in participants
    participant_ids = list(set(conversation_data.participant_ids + [current_user.id]))
    
    conversation_dict = conversation_data.model_dump(exclude={"participant_ids"})
    conversation = repo.create(conversation_dict, participant_ids)
    
    conversation.unread_count = 0
    return conversation


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
def get_conversation_by_id(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get conversation by ID."""
    repo = ConversationRepository(db)
    message_repo = MessageRepository(db)
    
    # Check if user is participant
    if not repo.is_participant(conversation_id, current_user.id):
        raise AuthorizationError("You don't have access to this conversation")
    
    conversation = repo.get_by_id(conversation_id)
    conversation.unread_count = message_repo.get_unread_count(conversation_id, current_user.id)
    
    return conversation


@router.put("/conversations/{conversation_id}", response_model=ConversationResponse)
def update_conversation(
    conversation_id: int,
    update_data: ConversationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update conversation (group name or participants)."""
    repo = ConversationRepository(db)
    
    # Check if user is participant
    if not repo.is_participant(conversation_id, current_user.id):
        raise AuthorizationError("You don't have access to this conversation")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    conversation = repo.update_by_id(conversation_id, update_dict)
    
    return conversation


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete conversation."""
    repo = ConversationRepository(db)
    
    # Check if user is participant
    if not repo.is_participant(conversation_id, current_user.id):
        raise AuthorizationError("You don't have access to this conversation")
    
    repo.delete_by_id(conversation_id)
    return None


# Message endpoints

@router.get("/conversations/{conversation_id}/messages", response_model=MessageListResponse)
def get_conversation_messages(
    conversation_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get messages for a conversation."""
    conv_repo = ConversationRepository(db)
    message_repo = MessageRepository(db)
    
    # Check if user is participant
    if not conv_repo.is_participant(conversation_id, current_user.id):
        raise AuthorizationError("You don't have access to this conversation")
    
    skip = (page - 1) * page_size
    messages, total = message_repo.get_conversation_messages(
        conversation_id,
        skip=skip,
        limit=page_size
    )
    
    # Add is_read flag for each message
    for message in messages:
        message.is_read = message.sender_id == current_user.id or any(
            mr.user_id == current_user.id for mr in message.read_by
        )
    
    return {
        "messages": messages,
        "total": total,
        "conversation_id": conversation_id
    }


@router.post("/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
def send_message(
    message_data: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a new message."""
    conv_repo = ConversationRepository(db)
    message_repo = MessageRepository(db)
    
    # Check if user is participant
    if not conv_repo.is_participant(message_data.conversation_id, current_user.id):
        raise AuthorizationError("You don't have access to this conversation")
    
    message_dict = message_data.model_dump()
    message_dict["sender_id"] = current_user.id
    
    message = message_repo.create(message_dict)
    message.is_read = False
    
    return message


@router.post("/messages/{message_id}/read")
def mark_message_as_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark a message as read."""
    message_repo = MessageRepository(db)
    conv_repo = ConversationRepository(db)
    
    message = message_repo.get_by_id(message_id)
    
    # Check if user is participant
    if not conv_repo.is_participant(message.conversation_id, current_user.id):
        raise AuthorizationError("You don't have access to this message")
    
    message_repo.mark_as_read(message_id, current_user.id)
    
    return {"message": "Marked as read"}
