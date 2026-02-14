from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware
import logging

from .core.config import settings
from .api.v1.routers import (
    auth_router,
    decks_router,
    cards_router,
    learning_router,
    tts_router,
)

import time
import uuid
from fastapi import Request, Response
from .core.logger import log

# Remove default basicConfig as it's handled in core.logger

# Middleware for Request Logging
async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id=request_id)
    
    start_time = time.time()
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        
        log.info(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration=process_time,
        )
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as e:
        process_time = time.time() - start_time
        log.error(
            "request_failed",
            method=request.method,
            path=request.url.path,
            duration=process_time,
            error=str(e),
            exc_info=True
        )
        raise e

import structlog # access contextvars


from contextlib import asynccontextmanager
from .db.session import engine
from .db.base import Base
from . import models  # noqa: F401 - register all models with Base.metadata

# Lifecycle handler using FastAPI's lifespan (replaces deprecated on_event handlers)
@asynccontextmanager
async def lifespan(app):
    # Ensure all tables exist (idempotent: only creates missing ones).
    # Alembic in docker-entrypoint.sh handles migrations; this is a fallback.
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown logic
    try:
        await engine.dispose()
    except Exception:
        log.exception("Error while disposing DB engine")

# Create FastAPI app with lifespan handling
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Flashcard-based learning application with spaced repetition",
    version=settings.VERSION,
    lifespan=lifespan,
)

app.middleware("http")(request_logging_middleware)

# API v1 router
from fastapi import APIRouter

api_v1 = APIRouter(prefix=settings.API_V1_PREFIX)
api_v1.include_router(auth_router)
api_v1.include_router(decks_router)
api_v1.include_router(cards_router)
api_v1.include_router(learning_router)
api_v1.include_router(tts_router)

app.include_router(api_v1)

# Mount static files for uploads
if settings.UPLOAD_DIR.exists():
    app.mount(
        "/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads"
    )


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_credentials=False,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_methods=["*"],
    allow_headers=["*"],
)

# TODO: Add rate limiting middleware (e.g., using `slowapi` or custom Redis-backed limiter)
# This is intentionally left as a placeholder for a later secure implementation.

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "api_version": "v1",
    }

