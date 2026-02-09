"""API v1 router aggregation."""
from fastapi import APIRouter

from .auth import router as auth_router
from .tasks import router as tasks_router
from .categories import router as categories_router
from .tags import router as tags_router
from .chat import router as chat_router
from .health import router as health_router

router = APIRouter()

# Include all routers
router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(tasks_router, prefix="/tasks", tags=["Tasks"])
router.include_router(categories_router, prefix="/categories", tags=["Categories"])
router.include_router(tags_router, prefix="/tags", tags=["Tags"])
router.include_router(chat_router, prefix="/chat", tags=["Chat"])
router.include_router(health_router, prefix="/health", tags=["Health"])
