"""Ain El Minya FastAPI Application Entry Point."""
import logging
import os
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

from fastapi import Depends, FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.api.v1.api import api_v1_router
from app.core.config import settings
from app.core.database import get_db
from app.core.limiter import limiter
from sqlalchemy.ext.asyncio import AsyncSession


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle startup and shutdown hooks."""
    logger.info("Starting Ain El Minya API (%s environment)", settings.APP_ENV)
    if settings.DATABASE_URL.startswith("sqlite"):
        from app.core.database import Base, engine, async_session_factory
        from app.core.seed import seed_data
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with async_session_factory() as session:
            await seed_data(session)
        logger.info("SQLite database tables verified and seeded successfully")
    yield
    logger.info("Shutting down Ain El Minya API")


app = FastAPI(
    title="Ain El Minya API",
    description="Smart Civic Reporting Platform for El Minya Governorate, Egypt",
    version="1.0.0",
    docs_url=f"{settings.API_V1_STR}/docs",
    redoc_url=f"{settings.API_V1_STR}/redoc",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# Attach rate limiter to app state
app.state.limiter = limiter


# Custom rate limit exceeded handler with bilingual error
async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    return JSONResponse(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        content={
            "code": "RATE_LIMIT_EXCEEDED",
            "message_ar": "تم تجاوز الحد المسموح به من الطلبات، يرجى الانتظار والمحاولة لاحقاً",
            "message_en": "Rate limit exceeded. Please wait and try again later.",
            "detail": str(exc),
        },
    )


app.add_exception_handler(RateLimitExceeded, custom_rate_limit_handler)

# CORS Middleware - allow localhost on any port for mobile/web/dashboard development
origins = settings.CORS_ORIGINS if isinstance(settings.CORS_ORIGINS, list) else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["Health"], status_code=status.HTTP_200_OK)
async def healthcheck():
    """Service health and operational status check."""
    return {
        "status": "ok",
        "app": "Ain El Minya API",
        "version": "1.0.0",
        "env": settings.APP_ENV,
    }


# Shortcuts and redirects for documentation and schema
@app.get("/docs", include_in_schema=False)
async def docs_redirect():
    """Redirect root /docs to versioned API docs."""
    return RedirectResponse(url=f"{settings.API_V1_STR}/docs", status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@app.get("/redoc", include_in_schema=False)
async def redoc_redirect():
    """Redirect root /redoc to versioned API redoc."""
    return RedirectResponse(url=f"{settings.API_V1_STR}/redoc", status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@app.get("/openapi.json", include_in_schema=False)
async def openapi_redirect():
    """Redirect root /openapi.json to versioned API OpenAPI schema."""
    return RedirectResponse(url=f"{settings.API_V1_STR}/openapi.json", status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@app.get("/photos/reports/{report_id}", include_in_schema=False)
async def report_photo(report_id: str, db: AsyncSession = Depends(get_db)):
    """Serve a report's evidence photo straight from the database.

    Render's container disk is wiped on every deploy, so the file on disk is
    only a cache; the durable copy lives in Postgres and this endpoint is the
    URL the app and the dashboard point at.
    """
    from uuid import UUID as _UUID

    from fastapi import HTTPException
    from fastapi.responses import Response
    from sqlalchemy import select as _select

    from app.models.reports import Report

    try:
        rid = _UUID(report_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found")

    result = await db.execute(_select(Report.photo_blob, Report.photo_mime).where(Report.id == rid))
    row = result.first()

    if not row or not row[0]:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found")

    return Response(
        content=bytes(row[0]),
        media_type=row[1] or "image/jpeg",
        headers={
            "Cache-Control": "public, max-age=604800",
            "Access-Control-Allow-Origin": "*",
        },
    )


# Mount uploads directory for static media
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Mount API v1 router
app.include_router(api_v1_router, prefix=settings.API_V1_STR)
