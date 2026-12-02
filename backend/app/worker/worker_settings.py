"""arq Worker Settings Configuration and CLI runner."""
from __future__ import annotations

import logging
from arq.connections import RedisSettings
from arq.cron import cron
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings
from app.services.ai_service import get_ai_service
from app.services.storage_service import get_storage_service
from app.worker.jobs import (
    aggregate_daily_snapshots_job,
    analyze_report_job,
    run_sla_check_job,
)

logger = logging.getLogger(__name__)


async def startup(ctx):
    """Worker startup hook: initializes async db engine and services."""
    logger.info("Initializing arq worker...")
    engine = create_async_engine(settings.DATABASE_URL, pool_pre_ping=True, future=True)
    sessionmaker = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
    ctx["engine"] = engine
    ctx["sessionmaker"] = sessionmaker
    ctx["ai_service"] = get_ai_service()
    ctx["storage_service"] = get_storage_service()


async def shutdown(ctx):
    """Worker shutdown hook: disposes db engine."""
    logger.info("Shutting down arq worker...")
    engine = ctx.get("engine")
    if engine:
        await engine.dispose()


class WorkerSettings:
    """Configuration class for arq worker."""
    redis_settings = RedisSettings.from_dsn(settings.REDIS_URL)
    on_startup = startup
    on_shutdown = shutdown
    functions = [
        analyze_report_job,
        run_sla_check_job,
        aggregate_daily_snapshots_job,
    ]
    cron_jobs = [
        cron(run_sla_check_job, minute={0, 30}),                   # Every 30 minutes
        cron(aggregate_daily_snapshots_job, hour={0}, minute={0}),  # Daily at midnight UTC
    ]


if __name__ == "__main__":
    from arq import run_worker
    run_worker(WorkerSettings)
