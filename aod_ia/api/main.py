"""
AOD-IA FastAPI Application
Main entry point for the API
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
from datetime import datetime
import sys

from ..db.database import init_db, get_db
from .router_aod import router as aod_router
from ..ai.ollama_client import get_ollama_client

# Configure logging
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="INFO"
)
logger.add(
    "logs/aod_ia.log",
    rotation="500 MB",
    retention="10 days",
    level="DEBUG"
)

# Create FastAPI app
app = FastAPI(
    title="AOD-IA API",
    description="Automated Operational Design with AI - Sistema de Diseño Operacional Automatizado",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Initialize database and services on startup
    """
    logger.info("Starting AOD-IA API Server")

    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

    # Validate Ollama connection
    try:
        ollama_client = get_ollama_client()
        if ollama_client.validate_connection():
            logger.info("Ollama connection validated")
        else:
            logger.warning("Ollama connection could not be validated")
    except Exception as e:
        logger.warning(f"Ollama validation failed: {e}")

    logger.info("AOD-IA API Server started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Cleanup on shutdown
    """
    logger.info("Shutting down AOD-IA API Server")


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint
    """
    return {
        "name": "AOD-IA API",
        "version": "1.0.0",
        "description": "Automated Operational Design with AI",
        "documentation": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint
    """
    # Check database
    db_status = "healthy"
    try:
        from sqlalchemy import text
        from ..db.database import engine
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
        logger.error(f"Database health check failed: {e}")

    # Check Ollama
    ollama_status = "healthy"
    try:
        ollama_client = get_ollama_client()
        if not ollama_client.validate_connection():
            ollama_status = "unhealthy: connection failed"
    except Exception as e:
        ollama_status = f"unhealthy: {str(e)}"
        logger.error(f"Ollama health check failed: {e}")

    overall_status = "healthy" if db_status == "healthy" and ollama_status == "healthy" else "degraded"

    return {
        "status": overall_status,
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "ollama": ollama_status,
        "components": {
            "agents": "operational",
            "api": "operational"
        }
    }


# Include routers
app.include_router(aod_router, prefix="/aod", tags=["Operational Design"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "aod_ia.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
