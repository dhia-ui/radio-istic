"""
Authentication endpoints.
"""
from fastapi import APIRouter, Depends, UploadFile, File, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional
import os
from datetime import datetime

from db.session import get_db
from utils.security import hash_password, verify_password, create_access_token
from utils.dependencies import get_current_user
from repository.user import UserRepository
from schemas.user import (
    UserCreate, UserLogin, UserUpdate, UserResponse, 
    TokenResponse, PasswordChange
)
from models.user import User
from exceptions.handlers import AuthenticationError, NoDataFound

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user."""
    repo = UserRepository(db)
    
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Create user
    user_dict = user_data.model_dump(exclude={"password"})
    user_dict["password"] = hashed_password
    user_dict["status"] = 'pending'  # New users are pending
    
    user = repo.create(user_dict)
    return user


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return JWT token."""
    repo = UserRepository(db)
    
    # Get user by email
    user = repo.get_by_email(credentials.email)
    
    if not user or not verify_password(credentials.password, user.password):
        raise AuthenticationError("Invalid email or password")
    
    if user.status != 'active':
        raise AuthenticationError(f"Account is {user.status}. Please contact an administrator.")
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Create access token
    token_data = {"sub": user.email, "user_id": user.id}
    access_token = create_access_token(token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Get current user info."""
    return current_user


@router.put("/me", response_model=UserResponse)
def update_profile(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update current user profile."""
    repo = UserRepository(db)
    
    # Update only provided fields
    update_dict = update_data.model_dump(exclude_unset=True)
    
    user = repo.update_by_id(current_user.id, update_dict)
    return user


@router.post("/change-password")
def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Change user password."""
    repo = UserRepository(db)
    
    # Verify old password
    if not verify_password(password_data.old_password, current_user.password):
        raise AuthenticationError("Current password is incorrect")
    
    # Hash new password
    new_hashed = hash_password(password_data.new_password)
    
    # Update password
    repo.update_by_id(current_user.id, {"password": new_hashed})
    
    return {"message": "Password changed successfully"}


@router.post("/upload-avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload user avatar."""
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "image/jpg", "image/webp"]
    if file.content_type not in allowed_types:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid file type. Only JPEG, PNG, and WebP are allowed."}
        )
    
    # Create uploads directory if it doesn't exist
    upload_dir = "uploads/avatars"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_extension = file.filename.split(".")[-1]
    filename = f"{current_user.id}_{datetime.now().timestamp()}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)
    
    # Save file
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Update user avatar
    repo = UserRepository(db)
    avatar_url = f"/uploads/avatars/{filename}"
    repo.update_by_id(current_user.id, {"avatar": avatar_url})
    
    return {"avatar_url": avatar_url}
