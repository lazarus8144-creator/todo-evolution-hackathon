"""
SP-T015: FastAPI application entry point

Initializes the FastAPI application with:
- CORS middleware for frontend access
- Exception handlers for consistent error responses
- Health check endpoint
- API versioning under /api/v1

Additional route modules will be registered here as they are implemented (T024, T035, T052, T064, T074, T080).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.api.errors import register_exception_handlers

# SP-T015: Initialize FastAPI application
app = FastAPI(
    title="Phase II Todo Backend API",
    description="Production-grade multi-user todo task management with JWT authentication",
    version="1.0.0",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc",  # ReDoc
    openapi_url="/openapi.json",
)

# SP-T015: Configure CORS middleware
# Allows frontend applications to access the API from configured origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# SP-T015: Register exception handlers
# Maps domain exceptions to HTTP responses with consistent error format
register_exception_handlers(app)

# SP-T015: Health check endpoint (no authentication required)
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring and load balancers.

    Returns:
        dict: Status and version information
    """
    return {
        "status": "healthy",
        "service": "Phase II Todo Backend API",
        "version": "1.0.0",
        "environment": settings.environment,
    }


# SP-T024: Register API v1 task routes
from src.api.v1.tasks import router as tasks_router

app.include_router(tasks_router, prefix="/api/v1", tags=["Tasks"])

# Register API v1 auth routes
from src.api.v1.auth import router as auth_router

app.include_router(auth_router, prefix="/api/v1", tags=["Authentication"])

# Phase 3: Register API v1 chat routes for AI chatbot
from src.api.v1.chat import router as chat_router

app.include_router(chat_router, prefix="/api/v1", tags=["Chat"])


# Application startup
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
    )
