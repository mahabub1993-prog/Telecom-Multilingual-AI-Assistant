
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.core.database import engine
from app.core.logging_config import logger
from app.core.exception_handlers import register_exception_handlers
from app.core.request_middleware import RequestIDMiddleware

from app.api.chat import router as chat_router
from app.api.complaints import router as complaints_router

from app.services.llm_service import llm_service


# ============================================================
# Application Lifespan
# ============================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""

    # --------------------------------------------------------
    # Database Connection Verification
    # --------------------------------------------------------

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info(
            "Database connection verified successfully."
        )

    except SQLAlchemyError:
        logger.exception(
            "Database connection failed during application startup."
        )
        raise

    # --------------------------------------------------------
    # Application Startup
    # --------------------------------------------------------

    logger.info(
        "Telecom AI Assistant application started successfully."
    )

    yield

    # --------------------------------------------------------
    # Application Shutdown
    # --------------------------------------------------------

    logger.info(
        "Telecom AI Assistant application is shutting down."
    )


# ============================================================
# FastAPI Application
# ============================================================

app = FastAPI(
    title=settings.app_name,
    description=(
        "A multilingual AI-powered telecom customer "
        "support assistant with secure complaint confirmation."
    ),
    version="1.0.0",
    debug=False,
    lifespan=lifespan,
)


# ============================================================
# Middleware
# ============================================================

app.add_middleware(RequestIDMiddleware)


# ============================================================
# Exception Handlers
# ============================================================

register_exception_handlers(app)


# ============================================================
# API Routers
# ============================================================

app.include_router(
    chat_router,
    prefix=settings.api_v1_prefix,
)

app.include_router(
    complaints_router,
    prefix=settings.api_v1_prefix,
)


# ============================================================
# General Endpoints
# ============================================================

@app.get("/", tags=["General"])
def root():
    """Welcome endpoint."""

    logger.info("Root endpoint accessed.")

    return {
        "message": "Welcome to Telecom Multilingual AI Assistant",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health", tags=["General"])
def health_check():
    """Application health check."""

    logger.info("Health check endpoint accessed.")

    return {
        "status": "healthy",
        "service": settings.app_name,
    }


@app.get("/info", tags=["General"])
def application_info():
    """Application information."""

    logger.info("Application information endpoint accessed.")

    return {
        "app_name": settings.app_name,
        "version": "1.0.0",
        "backend": "FastAPI",
        "llm_provider": "Groq",
        "llm_model": settings.groq_model,
        "environment": settings.app_env,
    }


# ============================================================
# LLM Helper
# ============================================================

def ask_groq(question: str) -> dict:
    """Send a question through the reusable LLM service."""

    logger.info("LLM service request initiated.")

    try:
        result = llm_service.generate_response(question)

        logger.info(
            "LLM service request completed successfully."
        )

        return result

    except Exception:
        logger.exception("LLM service request failed.")
        raise


# ============================================================
# Application Entry Point
# ============================================================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
