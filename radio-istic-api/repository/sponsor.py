"""
Sponsor repository for database operations.
"""
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from models.sponsor import Sponsor
from exceptions.handlers import NoDataFound, DatabaseError


class SponsorRepository:
    """Repository for Sponsor model CRUD operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, sponsor_data: Dict[str, Any]) -> Sponsor:
        """Create a new sponsor."""
        try:
            sponsor = Sponsor(**sponsor_data)
            self.db.add(sponsor)
            self.db.commit()
            self.db.refresh(sponsor)
            return sponsor
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to create sponsor: {str(e)}")
    
    def get_by_id(self, sponsor_id: int) -> Sponsor:
        """Get sponsor by ID."""
        sponsor = self.db.query(Sponsor).filter(
            Sponsor.id == sponsor_id,
            Sponsor.deleted == False
        ).first()
        
        if not sponsor:
            raise NoDataFound(f"Sponsor with id {sponsor_id} not found")
        
        return sponsor
    
    def get_all(self, skip: int = 0, limit: int = 100) -> tuple[List[Sponsor], int]:
        """Get all sponsors with pagination."""
        query = self.db.query(Sponsor).filter(Sponsor.deleted == False)
        
        total = query.count()
        sponsors = query.order_by(Sponsor.created_at.desc()).offset(skip).limit(limit).all()
        
        return sponsors, total
    
    def update_by_id(self, sponsor_id: int, update_data: Dict[str, Any]) -> Sponsor:
        """Update sponsor by ID."""
        try:
            sponsor = self.get_by_id(sponsor_id)
            
            for key, value in update_data.items():
                if hasattr(sponsor, key) and value is not None:
                    setattr(sponsor, key, value)
            
            self.db.commit()
            self.db.refresh(sponsor)
            return sponsor
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to update sponsor: {str(e)}")
    
    def delete_by_id(self, sponsor_id: int) -> bool:
        """Soft delete sponsor by ID."""
        try:
            sponsor = self.get_by_id(sponsor_id)
            sponsor.deleted = True
            
            self.db.commit()
            return True
        except NoDataFound:
            raise
        except Exception as e:
            self.db.rollback()
            raise DatabaseError(f"Failed to delete sponsor: {str(e)}")
