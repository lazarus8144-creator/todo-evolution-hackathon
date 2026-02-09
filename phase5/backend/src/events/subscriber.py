"""Event subscriber using Dapr pub/sub."""
from typing import Callable, Dict

import structlog
from fastapi import APIRouter, Request

from ..config import get_settings

settings = get_settings()
logger = structlog.get_logger(__name__)

# Router for Dapr subscription endpoints
router = APIRouter()

# Event handlers registry
_handlers: Dict[str, Callable] = {}


def register_handler(event_type: str, handler: Callable) -> None:
    """Register an event handler."""
    _handlers[event_type] = handler
    logger.info("Event handler registered", event_type=event_type)


@router.get("/dapr/subscribe")
async def subscribe():
    """Dapr subscription configuration endpoint."""
    return [
        {
            "pubsubname": settings.pubsub_name,
            "topic": "todo-events",
            "route": "/events/todo",
        },
        {
            "pubsubname": settings.pubsub_name,
            "topic": "reminder-events",
            "route": "/events/reminder",
        },
        {
            "pubsubname": settings.pubsub_name,
            "topic": "realtime-updates",
            "route": "/events/realtime",
        },
    ]


@router.post("/events/todo")
async def handle_todo_event(request: Request):
    """Handle todo events from Dapr."""
    try:
        data = await request.json()
        event_type = data.get("event_type")

        logger.info("Received todo event", event_type=event_type, data=data)

        handler = _handlers.get(event_type)
        if handler:
            await handler(data)
        else:
            logger.warning("No handler for event type", event_type=event_type)

        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error("Failed to handle todo event", error=str(e))
        return {"status": "RETRY"}


@router.post("/events/reminder")
async def handle_reminder_event(request: Request):
    """Handle reminder events from Dapr."""
    try:
        data = await request.json()
        event_type = data.get("event_type")

        logger.info("Received reminder event", event_type=event_type, data=data)

        handler = _handlers.get(event_type)
        if handler:
            await handler(data)
        else:
            logger.warning("No handler for event type", event_type=event_type)

        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error("Failed to handle reminder event", error=str(e))
        return {"status": "RETRY"}


@router.post("/events/realtime")
async def handle_realtime_event(request: Request):
    """Handle realtime update events from Dapr."""
    try:
        data = await request.json()
        event_type = data.get("event_type")

        logger.info("Received realtime event", event_type=event_type, data=data)

        # Forward to WebSocket clients
        # TODO: Implement WebSocket broadcasting

        return {"status": "SUCCESS"}
    except Exception as e:
        logger.error("Failed to handle realtime event", error=str(e))
        return {"status": "RETRY"}


class EventSubscriber:
    """Subscribe to and handle events."""

    def __init__(self):
        self.router = router

    def on(self, event_type: str):
        """Decorator to register an event handler."""
        def decorator(handler: Callable):
            register_handler(event_type, handler)
            return handler
        return decorator
