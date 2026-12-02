"""Categories API endpoints."""
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.categories import ReportCategory
from app.schemas.category import CategoryResponse

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get(
    "",
    response_model=List[CategoryResponse],
    status_code=status.HTTP_200_OK,
    summary="List active report categories",
)
async def list_categories(
    db: AsyncSession = Depends(get_db),
):
    """Return all active report categories ordered by priority."""
    query = (
        select(ReportCategory)
        .where(ReportCategory.is_active == True)
        .order_by(ReportCategory.priority.asc())
    )
    result = await db.execute(query)
    categories = result.scalars().all()
    return list(categories)
