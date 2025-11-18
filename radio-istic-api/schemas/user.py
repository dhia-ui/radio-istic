"""
User schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from pydantic import BaseModel, EmailStr, field_validator, Field, model_validator
import json

# Type aliases for string literals
FieldOfStudy = Literal['GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT']
UserRole = Literal['admin', 'president', 'vice-president', 'events-organizer', 'media-responsable', 'sponsor-manager', 'member']
UserStatus = Literal['pending', 'active', 'suspended', 'inactive']


class UserBase(BaseModel):
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    field: Optional[FieldOfStudy] = None
    year: Optional[int] = Field(None, ge=1, le=3)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=72)
    motivation: Optional[str] = None
    projects: Optional[List[Dict[str, Any]]] = None
    skills: Optional[List[str]] = None
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password doesn't exceed bcrypt's 72-byte limit."""
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Password cannot be longer than 72 bytes')
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    field: Optional[FieldOfStudy] = None
    year: Optional[int] = Field(None, ge=1, le=3)
    motivation: Optional[str] = None
    projects: Optional[List[Dict[str, Any]]] = None
    skills: Optional[List[str]] = None


class PasswordChange(BaseModel):
    old_password: str
    new_password: str = Field(..., min_length=8, max_length=72)
    
    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password doesn't exceed bcrypt's 72-byte limit."""
        if len(v.encode('utf-8')) > 72:
            raise ValueError('Password cannot be longer than 72 bytes')
        return v


class UserResponse(UserBase):
    id: int
    avatar: Optional[str] = None
    motivation: Optional[str] = None
    projects: Optional[List[Dict[str, Any]]] = None
    skills: Optional[List[str]] = None
    role: UserRole
    is_bureau: bool
    points: int
    status: UserStatus
    created_at: datetime
    last_login: Optional[datetime] = None
    
    @model_validator(mode='before')
    @classmethod
    def parse_json_fields(cls, data: Any) -> Any:
        """Parse JSON string fields back to lists/dicts."""
        # Handle both dict and SQLAlchemy model objects
        if hasattr(data, '__dict__'):
            # SQLAlchemy model object
            data_dict = {}
            for key in dir(data):
                if not key.startswith('_') and not callable(getattr(data, key)):
                    try:
                        data_dict[key] = getattr(data, key)
                    except:
                        pass
            data = data_dict
        
        if isinstance(data, dict):
            # Parse projects if it's a JSON string
            if 'projects' in data and isinstance(data['projects'], str):
                try:
                    data['projects'] = json.loads(data['projects']) if data['projects'] else None
                except (json.JSONDecodeError, TypeError):
                    data['projects'] = None
            
            # Parse skills if it's a JSON string
            if 'skills' in data and isinstance(data['skills'], str):
                try:
                    data['skills'] = json.loads(data['skills']) if data['skills'] else None
                except (json.JSONDecodeError, TypeError):
                    data['skills'] = None
        
        return data
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    users: List[UserResponse]
    total: int
    page: int
    page_size: int


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class PointsUpdate(BaseModel):
    points: int = Field(..., description="Points to add (positive) or subtract (negative)")


class RoleUpdate(BaseModel):
    role: UserRole
    is_bureau: Optional[bool] = None


class BureauMemberResponse(UserResponse):
    """Extended response for bureau members with additional info."""
    pass


class MemberStatsResponse(BaseModel):
    total_members: int
    active_members: int
    pending_members: int
    inactive_members: int
    bureau_members: int
    members_by_field: Dict[str, int]
    members_by_year: Dict[str, int]
