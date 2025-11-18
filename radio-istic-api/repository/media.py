"""
Media repository for database operations.
"""
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from models.media import Media
from exceptions.handlers import NoDataFound, DatabaseError


class MediaRepository:
    """Repository for Media model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, media_data: Dict[str, Any]) -> Media:
        """Create a new media item."""
        try:
            media = Media(**media_data)
            self.db.add(media)
            self.db.commit()
            self.db.refresh(media)
            return media
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create media: {str(e)}")
    
    def get_by_id(self, media_id: int) -> Media:
        """Get media by ID."""
        media = self.db.query(Media).filter(
            Media.id == media_id,
            Media.deleted == False
        ).first()
        
        if not media:
            raise NoDataFound(f"Media with id {media_id} not found")
        
        return media
    
    def get_all(self, skip: int = 0, limit: int = 100) -> tuple[List[Media], int]:
        """Get all media items with pagination."""
        query = self.db.query(Media).filter(Media.deleted == False)
        
        total = query.count()
        media = query.order_by(Media.created_at.desc()).offset(skip).limit(limit).all()
        
        return media, total
    
    def update_by_id(self, media_id: int, update_data: Dict[str, Any]) -> Media:
        """Update media by ID."""
        try:
            media = self.get_by_id(media_id)
            
            for key, value in update_data.items():
                if hasattr(media, key) and value is not None:
                    setattr(media, key, value)
            
            self.db.commit()
            self.db.refresh(media)
            return media
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update media: {str(e)}")
    
    def delete_by_id(self, media_id: int) -> bool:
        """Soft delete media by ID."""
        try:
            media = self.get_by_id(media_id)
            media.deleted = True
            
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete media: {str(e)}")
