"""Data models for Todo Console App.

This module defines the core data structures including:
- Task: Immutable task entity
- Custom exceptions for error handling

[Task: T-004, T-005] Data models and exceptions
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any


# ===== Task Entity =====

@dataclass(frozen=True)
class Task:
    """Immutable task entity.

    Attributes:
        id: Unique task identifier (auto-assigned)
        title: Task title (1-200 characters)
        description: Task description (0-1000 characters)
        completed: Completion status (True = complete, False = incomplete)
        created_at: Creation timestamp (UTC, for sorting newest-first)
    """

    id: int
    title: str
    description: str
    completed: bool
    created_at: datetime

    def to_dict(self) -> dict[str, Any]:
        """Serialize task to dictionary.

        Returns:
            Dictionary with all task attributes, datetime as ISO string
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "completed": self.completed,
            "created_at": self.created_at.isoformat(),
        }

    def __str__(self) -> str:
        """Human-readable string representation.

        Returns:
            Formatted string with task details
        """
        status = "✓" if self.completed else "✗"
        desc = f" - {self.description}" if self.description else ""
        return f"[{self.id}] {status} {self.title}{desc}"


# ===== Custom Exceptions =====

class TodoAppError(Exception):
    """Base exception for all todo app errors."""

    pass


class TaskNotFoundError(TodoAppError):
    """Raised when a task ID does not exist."""

    def __init__(self, task_id: int, available_ids: list[int]):
        self.task_id = task_id
        self.available_ids = available_ids
        super().__init__(f"Task ID {task_id} not found")


class ValidationError(TodoAppError):
    """Raised when user input fails validation."""

    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")
