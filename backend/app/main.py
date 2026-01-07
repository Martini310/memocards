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

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

from contextlib import asynccontextmanager
from .db.session import engine

# Lifecycle handler using FastAPI's lifespan (replaces deprecated on_event handlers)
@asynccontextmanager
async def lifespan(app):
    # Startup logic (if needed) can go here
    yield
    # Shutdown logic
    try:
        await engine.dispose()
    except Exception:
        logger.exception("Error while disposing DB engine")

# Create FastAPI app with lifespan handling
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Flashcard-based learning application with spaced repetition",
    version=settings.VERSION,
    lifespan=lifespan,
)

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
    allow_origins=settings.CORS_ORIGINS,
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

