"""
Media endpoints.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from db.session import get_db
from utils.dependencies import get_current_user, require_roles
from repository.media import MediaRepository
from schemas.media import MediaCreate, MediaUpdate, MediaResponse, MediaListResponse
from models.user import User

router = APIRouter(prefix="/media", tags=["Media"])


@router.get("", response_model=MediaListResponse)
def get_media(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all media items with pagination."""
    repo = MediaRepository(db)
    
    skip = (page - 1) * page_size
    media, total = repo.get_all(skip=skip, limit=page_size)
    
    return {
        "media": media,
        "total": total
    }


@router.post("", response_model=MediaResponse, status_code=status.HTTP_201_CREATED)
def create_media(
    media_data: MediaCreate,
    current_user: User = Depends(require_roles(['admin', 'media-responsable'])),
    db: Session = Depends(get_db)
):
    """Create a new media item (admin or media responsable only)."""
    repo = MediaRepository(db)
    
    media_dict = media_data.model_dump()
    media = repo.create(media_dict)
    
    return media


@router.delete("/{media_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_media(
    media_id: int,
    current_user: User = Depends(require_roles(['admin', 'media-responsable'])),
    db: Session = Depends(get_db)
):
    """Soft delete media item (admin or media responsable only)."""
    repo = MediaRepository(db)
    repo.delete_by_id(media_id)
    return None
