"""Health check endpoints for Kubernetes probes."""
from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ...database import get_session
from ...config import get_settings

router = APIRouter()
settings = get_settings()


@router.get("/live")
async def liveness() -> dict:
    """Kubernetes liveness probe - checks if app is running."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.app_version,
    }


@router.get("/ready")
async def readiness(
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Kubernetes readiness probe - checks if app can serve traffic."""
    checks = {
        "database": False,
        "redis": False,
    }
    errors = []

    # Check database connection
    try:
        await session.execute(text("SELECT 1"))
        checks["database"] = True
    except Exception as e:
        errors.append(f"Database: {str(e)}")

    # Check Redis connection (if configured)
    if settings.redis_url:
        try:
            import redis.asyncio as redis
            r = redis.from_url(settings.redis_url)
            await r.ping()
            await r.close()
            checks["redis"] = True
        except Exception as e:
            errors.append(f"Redis: {str(e)}")
    else:
        checks["redis"] = True  # Skip if not configured

    all_healthy = all(checks.values())

    return {
        "status": "ready" if all_healthy else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": checks,
        "errors": errors if errors else None,
    }


@router.get("/startup")
async def startup(
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Kubernetes startup probe - checks if app has started successfully."""
    try:
        await session.execute(text("SELECT 1"))
        return {
            "status": "started",
            "timestamp": datetime.utcnow().isoformat(),
            "version": settings.app_version,
        }
    except Exception as e:
        return {
            "status": "starting",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e),
        }
