"""
User repository for database operations.
"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from models.user import User
from exceptions.handlers import NoDataFound, UniqueViolation, DatabaseError
import json


class UserRepository:
    """Repository for User model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, user_data: Dict[str, Any]) -> User:
        """Create a new user."""
        try:
            # Check if email already exists
            existing = self.db.query(User).filter(
                User.email == user_data['email'],
                User.deleted == False
            ).first()
            
            if existing:
                raise UniqueViolation(f"User with email {user_data['email']} already exists")
            
            # Convert lists/dicts to JSON strings for PostgreSQL
            if 'projects' in user_data and user_data['projects'] is not None:
                user_data['projects'] = json.dumps(user_data['projects'])
            if 'skills' in user_data and user_data['skills'] is not None:
                user_data['skills'] = json.dumps(user_data['skills'])
            
            user = User(**user_data)
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            return user
        except UniqueViolation:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create user: {str(e)}")
    
    def get_by_id(self, user_id: int) -> User:
        """Get user by ID."""
        user = self.db.query(User).filter(
            User.id == user_id,
            User.deleted == False
        ).first()
        
        if not user:
            raise NoDataFound(f"User with id {user_id} not found")
        
        return user
    
    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.db.query(User).filter(
            User.email == email,
            User.deleted == False
        ).first()
    
    def get_filtered(
        self,
        skip: int = 0,
        limit: int = 100,
        role: Optional[str] = None,
        status: Optional[str] = None,
        field: Optional[str] = None,
        year: Optional[int] = None,
        is_bureau: Optional[bool] = None,
        search: Optional[str] = None
    ) -> tuple[List[User], int]:
        """Get filtered list of users with pagination."""
        query = self.db.query(User).filter(User.deleted == False)
        
        if role:
            query = query.filter(User.role == role)
        
        if status:
            query = query.filter(User.status == status)
        
        if field:
            query = query.filter(User.field == field)
        
        if year:
            query = query.filter(User.year == year)
        
        if is_bureau is not None:
            query = query.filter(User.is_bureau == is_bureau)
        
        if search:
            search_filter = or_(
                User.first_name.ilike(f"%{search}%"),
                User.last_name.ilike(f"%{search}%"),
                User.email.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        total = query.count()
        users = query.order_by(User.points.desc(), User.created_at.desc()).offset(skip).limit(limit).all()
        
        return users, total
    
    def get_bureau_members(self) -> List[User]:
        """Get all bureau members."""
        return self.db.query(User).filter(
            User.is_bureau == True,
            User.deleted == False
        ).order_by(User.role).all()
    
    def get_leaderboard(self, limit: int = 10) -> List[User]:
        """Get top users by points."""
        return self.db.query(User).filter(
            User.deleted == False,
            User.status == 'active'
        ).order_by(User.points.desc()).limit(limit).all()
    
    def update_by_id(self, user_id: int, update_data: Dict[str, Any]) -> User:
        """Update user by ID."""
        try:
            user = self.get_by_id(user_id)
            
            # Convert lists/dicts to JSON strings for PostgreSQL
            if 'projects' in update_data and update_data['projects'] is not None:
                update_data['projects'] = json.dumps(update_data['projects'])
            if 'skills' in update_data and update_data['skills'] is not None:
                update_data['skills'] = json.dumps(update_data['skills'])
            
            for key, value in update_data.items():
                if hasattr(user, key) and value is not None:
                    setattr(user, key, value)
            
            self.db.commit()
            self.db.refresh(user)
            return user
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update user: {str(e)}")
    
    def update_points(self, user_id: int, points: int) -> User:
        """Update user points (add or subtract)."""
        user = self.get_by_id(user_id)
        user.points = max(0, user.points + points)  # Don't allow negative points
        
        try:
            self.db.commit()
            self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update points: {str(e)}")
    
    def update_role(self, user_id: int, role: str, is_bureau: Optional[bool] = None) -> User:
        """Update user role and bureau status."""
        user = self.get_by_id(user_id)
        user.role = role
        
        if is_bureau is not None:
            user.is_bureau = is_bureau
        
        try:
            self.db.commit()
            self.db.refresh(user)
            return user
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update role: {str(e)}")
    
    def delete_by_id(self, user_id: int) -> bool:
        """Soft delete user by ID."""
        try:
            user = self.get_by_id(user_id)
            user.deleted = True
            user.status = 'inactive'
            
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete user: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get user statistics."""
        total = self.db.query(func.count(User.id)).filter(User.deleted == False).scalar()
        active = self.db.query(func.count(User.id)).filter(
            User.deleted == False,
            User.status == 'active'
        ).scalar()
        pending = self.db.query(func.count(User.id)).filter(
            User.deleted == False,
            User.status == 'pending'
        ).scalar()
        inactive = self.db.query(func.count(User.id)).filter(
            User.deleted == False,
            User.status == 'inactive'
        ).scalar()
        bureau = self.db.query(func.count(User.id)).filter(
            User.deleted == False,
            User.is_bureau == True
        ).scalar()
        
        # Count by field
        fields = ['GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT']
        by_field = {}
        for field in fields:
            count = self.db.query(func.count(User.id)).filter(
                User.deleted == False,
                User.field == field
            ).scalar()
            by_field[field] = count
        
        # Count by year
        by_year = {}
        for year in [1, 2, 3]:
            count = self.db.query(func.count(User.id)).filter(
                User.deleted == False,
                User.year == year
            ).scalar()
            by_year[str(year)] = count
        
        return {
            "total_members": total,
            "active_members": active,
            "pending_members": pending,
            "inactive_members": inactive,
            "bureau_members": bureau,
            "members_by_field": by_field,
            "members_by_year": by_year
        }
