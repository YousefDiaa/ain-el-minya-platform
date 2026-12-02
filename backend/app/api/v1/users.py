"""User management API endpoints (profile, admin user listing)."""
from typing import List, Optional
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user, require_role
from app.models.users import RoleEnum, User
from app.schemas.user import UserAdminUpdate, UserResponse, UserUpdate

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user profile",
)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    """Return profile details for the currently authenticated user."""
    return current_user


@router.patch(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Update current user profile",
)
async def update_my_profile(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update profile fields (names, email, avatar)."""
    if payload.name_ar is not None:
        current_user.name_ar = payload.name_ar
    if payload.name_en is not None:
        current_user.name_en = payload.name_en
    if payload.email is not None:
        # Check email uniqueness if modified
        if payload.email != current_user.email:
            existing = await db.execute(select(User).where(User.email == payload.email))
            if existing.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail={"code": "EMAIL_EXISTS", "message_en": "Email already in use"},
                )
        current_user.email = payload.email
    if payload.avatar_url is not None:
        current_user.avatar_url = payload.avatar_url

    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.get(
    "",
    response_model=List[UserResponse],
    status_code=status.HTTP_200_OK,
    summary="Admin listing of all platform users",
)
async def list_users(
    role: Optional[str] = Query(None, description="Filter by role"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(require_role(RoleEnum.SUPER_ADMIN.value, RoleEnum.SUPERVISOR.value)),
    db: AsyncSession = Depends(get_db),
):
    """
    List registered users with optional role filtering and pagination.
    Restricted to super_admin and supervisor roles.
    """
    query = select(User).order_by(User.created_at.desc()).offset(offset).limit(limit)
    if role:
        query = query.where(User.role == role)

    result = await db.execute(query)
    users = result.scalars().all()
    return list(users)


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Admin update user role or ban status",
)
async def admin_update_user(
    user_id: uuid.UUID,
    payload: UserAdminUpdate,
    current_user: User = Depends(require_role(RoleEnum.SUPER_ADMIN.value)),
    db: AsyncSession = Depends(get_db),
):
    """
    Update user role, ban status, or verification.
    Restricted to super_admin role.
    """
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "USER_NOT_FOUND", "message_en": "User not found"},
        )

    if payload.role is not None:
        user.role = payload.role
    if payload.is_banned is not None:
        user.is_banned = payload.is_banned
    if payload.ban_reason is not None:
        user.ban_reason = payload.ban_reason
    if payload.is_verified is not None:
        user.is_verified = payload.is_verified

    await db.commit()
    await db.refresh(user)
    return user
