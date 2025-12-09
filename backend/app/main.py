"""
Main FastAPI application.
Entry point for the personal finance journal backend.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from contextlib import asynccontextmanager

from .config import settings
from .database import create_db_and_tables, init_default_user
from .routers import budgeting, journaling
from .schemas import HealthResponse
from .services.parsing import parsing_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    logger.info("Starting Personal Finance Journal API")
    create_db_and_tables()
    init_default_user()
    logger.info(f"LLM available: {parsing_service.is_llm_available()}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Personal Finance Journal API")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="Local-first personal journaling and budgeting assistant",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(budgeting.router)
app.include_router(journaling.router)


@app.get("/", tags=["root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Personal Finance Journal API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/api/health", response_model=HealthResponse, tags=["health"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        database="connected",
        llm_available=parsing_service.is_llm_available()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=settings.debug
    )