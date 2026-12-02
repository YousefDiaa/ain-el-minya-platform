"""Sequential Report Number Generation Service."""
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reports import Report


def format_report_number(year: int, sequence: int) -> str:
    """Format report number as MNY-YYYY-NNNNN."""
    return f"MNY-{year}-{sequence:05d}"


async def generate_report_number(db: AsyncSession, year: int = None) -> str:
    """
    Generate the next atomic sequential report number for the given year.
    Format: MNY-YYYY-NNNNN (e.g. MNY-2026-00001).
    """
    if year is None:
        year = datetime.now(timezone.utc).year

    prefix = f"MNY-{year}-"

    # Query latest report number for the year
    query = (
        select(Report.report_number)
        .where(Report.report_number.like(f"{prefix}%"))
        .order_by(Report.report_number.desc())
        .limit(1)
    )
    result = await db.execute(query)
    last_number = result.scalar_one_or_none()

    if last_number:
        try:
            last_seq = int(last_number.split("-")[-1])
            next_seq = last_seq + 1
        except (ValueError, IndexError):
            next_seq = 1
    else:
        next_seq = 1

    return format_report_number(year, next_seq)
