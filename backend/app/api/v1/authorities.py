"""Authorities API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.authorities import Authority
from app.schemas.authority import AuthorityResponse

router = APIRouter(prefix="/authorities", tags=["Authorities"])


@router.get(
    "",
    response_model=List[AuthorityResponse],
    status_code=status.HTTP_200_OK,
    summary="List civic authorities",
)
async def list_authorities(
    db: AsyncSession = Depends(get_db),
):
    """Return all registered civic authorities."""
    query = select(Authority).order_by(Authority.name_ar.asc())
    result = await db.execute(query)
    authorities = result.scalars().all()
    return list(authorities)
