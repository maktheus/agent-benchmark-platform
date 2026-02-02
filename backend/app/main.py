from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog

from app.config import settings

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Setup error handlers
from app.api.errors import setup_error_handlers
setup_error_handlers(app)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Run on startup"""
    logger.info("application_startup", version=settings.VERSION)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on shutdown"""
    logger.info("application_shutdown")


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "version": settings.VERSION,
        "app": settings.APP_NAME
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Agent Benchmark API",
        "version": settings.VERSION,
        "docs": "/api/docs"
    }


# Register routers
from app.api import models, agents, runs

app.include_router(models.router, prefix="/api", tags=["models"])
app.include_router(agents.router, prefix="/api", tags=["agents"])
app.include_router(runs.router, prefix="/api", tags=["runs"])
# app.include_router(leaderboard.router, prefix="/api", tags=["leaderboard"])
