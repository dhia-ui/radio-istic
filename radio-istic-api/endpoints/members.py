"""
Members endpoints.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import Optional

from db.session import get_db
from utils.dependencies import get_current_user, require_admin, require_bureau
from repository.user import UserRepository
from schemas.user import (
    UserResponse, UserListResponse, PointsUpdate, RoleUpdate,
    BureauMemberResponse, MemberStatsResponse
)
from models.user import User

router = APIRouter(prefix="/members", tags=["Members"])


@router.get("", response_model=UserListResponse)
def get_members(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    role: Optional[str] = None,
    status: Optional[str] = None,
    field: Optional[str] = None,
    year: Optional[int] = Query(None, ge=1, le=3),
    is_bureau: Optional[bool] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get list of members with filtering and pagination."""
    repo = UserRepository(db)
    
    skip = (page - 1) * page_size
    users, total = repo.get_filtered(
        skip=skip,
        limit=page_size,
        role=role,
        status=status,
        field=field,
        year=year,
        is_bureau=is_bureau,
        search=search
    )
    
    return {
        "users": users,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/leaderboard", response_model=list[UserResponse])
def get_leaderboard(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get top members by points (leaderboard)."""
    repo = UserRepository(db)
    return repo.get_leaderboard(limit=limit)


@router.get("/bureau", response_model=list[BureauMemberResponse])
def get_bureau_members(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all bureau members."""
    repo = UserRepository(db)
    return repo.get_bureau_members()


@router.get("/stats", response_model=MemberStatsResponse)
def get_member_stats(
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Get member statistics (bureau only)."""
    repo = UserRepository(db)
    return repo.get_stats()


@router.get("/{user_id}", response_model=UserResponse)
def get_member_by_id(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get member by ID."""
    repo = UserRepository(db)
    return repo.get_by_id(user_id)


@router.patch("/{user_id}/points", response_model=UserResponse)
def update_member_points(
    user_id: int,
    points_data: PointsUpdate,
    current_user: User = Depends(require_bureau),
    db: Session = Depends(get_db)
):
    """Update member points (bureau only)."""
    repo = UserRepository(db)
    return repo.update_points(user_id, points_data.points)


@router.patch("/{user_id}/role", response_model=UserResponse)
def update_member_role(
    user_id: int,
    role_data: RoleUpdate,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Update member role (admin only)."""
    repo = UserRepository(db)
    return repo.update_role(user_id, role_data.role, role_data.is_bureau)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_member(
    user_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Soft delete member (admin only)."""
    repo = UserRepository(db)
    repo.delete_by_id(user_id)
    return None
