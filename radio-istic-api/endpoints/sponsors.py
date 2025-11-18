"""
Sponsors endpoints.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from db.session import get_db
from utils.dependencies import get_current_user, require_roles
from repository.sponsor import SponsorRepository
from schemas.sponsor import (
    SponsorCreate, SponsorUpdate, SponsorResponse, SponsorListResponse
)
from models.user import User

router = APIRouter(prefix="/sponsors", tags=["Sponsors"])


@router.get("", response_model=SponsorListResponse)
def get_sponsors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all sponsors with pagination."""
    repo = SponsorRepository(db)
    
    skip = (page - 1) * page_size
    sponsors, total = repo.get_all(skip=skip, limit=page_size)
    
    return {
        "sponsors": sponsors,
        "total": total
    }


@router.post("", response_model=SponsorResponse, status_code=status.HTTP_201_CREATED)
def create_sponsor(
    sponsor_data: SponsorCreate,
    current_user: User = Depends(require_roles(['admin', 'sponsor-manager'])),
    db: Session = Depends(get_db)
):
    """Create a new sponsor (admin or sponsor manager only)."""
    repo = SponsorRepository(db)
    
    sponsor_dict = sponsor_data.model_dump()
    sponsor = repo.create(sponsor_dict)
    
    return sponsor


@router.put("/{sponsor_id}", response_model=SponsorResponse)
def update_sponsor(
    sponsor_id: int,
    update_data: SponsorUpdate,
    current_user: User = Depends(require_roles(['admin', 'sponsor-manager'])),
    db: Session = Depends(get_db)
):
    """Update sponsor (admin or sponsor manager only)."""
    repo = SponsorRepository(db)
    
    update_dict = update_data.model_dump(exclude_unset=True)
    sponsor = repo.update_by_id(sponsor_id, update_dict)
    
    return sponsor


@router.delete("/{sponsor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sponsor(
    sponsor_id: int,
    current_user: User = Depends(require_roles(['admin', 'sponsor-manager'])),
    db: Session = Depends(get_db)
):
    """Soft delete sponsor (admin or sponsor manager only)."""
    repo = SponsorRepository(db)
    repo.delete_by_id(sponsor_id)
    return None
