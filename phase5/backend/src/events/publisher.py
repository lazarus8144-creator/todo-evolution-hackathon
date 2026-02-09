"""Event publisher using Dapr pub/sub."""
import json
from typing import Any

import httpx
import structlog

from ..config import get_settings

settings = get_settings()
logger = structlog.get_logger(__name__)


class EventPublisher:
    """Publish events to Dapr pub/sub."""

    def __init__(self):
        self.dapr_url = f"http://localhost:{settings.dapr_http_port}"
        self.pubsub_name = settings.pubsub_name

    async def publish(self, topic: str, data: dict[str, Any]) -> bool:
        """Publish an event to a topic."""
        url = f"{self.dapr_url}/v1.0/publish/{self.pubsub_name}/{topic}"

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    json=data,
                    headers={"Content-Type": "application/json"},
                )
                response.raise_for_status()
                logger.info(
                    "Event published",
                    topic=topic,
                    data_keys=list(data.keys()),
                )
                return True
        except httpx.HTTPError as e:
            logger.error(
                "Failed to publish event",
                topic=topic,
                error=str(e),
            )
            return False

    async def publish_task_created(self, task_id: str, user_id: str) -> bool:
        """Publish task created event."""
        return await self.publish(
            "todo-events",
            {
                "event_type": "task.created",
                "task_id": task_id,
                "user_id": user_id,
            },
        )

    async def publish_task_completed(self, task_id: str, user_id: str) -> bool:
        """Publish task completed event."""
        return await self.publish(
            "todo-events",
            {
                "event_type": "task.completed",
                "task_id": task_id,
                "user_id": user_id,
            },
        )

    async def publish_task_deleted(self, task_id: str, user_id: str) -> bool:
        """Publish task deleted event."""
        return await self.publish(
            "todo-events",
            {
                "event_type": "task.deleted",
                "task_id": task_id,
                "user_id": user_id,
            },
        )

    async def publish_reminder_due(self, reminder_id: str, task_id: str, user_id: str) -> bool:
        """Publish reminder due event."""
        return await self.publish(
            "reminder-events",
            {
                "event_type": "reminder.due",
                "reminder_id": reminder_id,
                "task_id": task_id,
                "user_id": user_id,
            },
        )
