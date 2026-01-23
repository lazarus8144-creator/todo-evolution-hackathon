"""Business logic for task management.

This module orchestrates task operations with validation and error handling.

[Task: T-016, T-017, T-018, T-019, T-020, T-021, T-033] TodoManager implementation
"""

from datetime import datetime
from dataclasses import replace

from src.storage import Storage
from src.models import Task, TaskNotFoundError
from src.validators import validate_title, validate_description


class TodoManager:
    """Orchestrates task operations with validation and error handling.

    Attributes:
        _storage: Storage instance for task persistence (injected dependency)
    """

    def __init__(self, storage: Storage) -> None:
        """Initialize TodoManager with storage dependency.

        Args:
            storage: Storage instance for task persistence
        """
        self._storage = storage

    def add_task(self, title: str, description: str = "") -> Task:
        """Create a new task with validated inputs.

        Args:
            title: Task title (1-200 characters, required)
            description: Task description (max 1000 characters, optional)

        Returns:
            Created Task object with assigned ID

        Raises:
            ValidationError: If title or description fail validation
        """
        validated_title = validate_title(title)
        validated_desc = validate_description(description)

        task_id = self._storage.generate_id()
        task = Task(
            id=task_id,
            title=validated_title,
            description=validated_desc,
            completed=False,
            created_at=datetime.now(),
        )

        self._storage.save(task)
        return task

    def get_all_tasks(self) -> list[Task]:
        """Retrieve all tasks sorted by creation time (newest first).

        Returns:
            List of all tasks, empty list if no tasks exist
        """
        return self._storage.get_all()

    def get_task(self, task_id: int) -> Task:
        """Retrieve a single task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            Task object with matching ID

        Raises:
            TaskNotFoundError: If task_id does not exist
        """
        task = self._storage.get(task_id)
        if task is None:
            available_ids = [t.id for t in self._storage.get_all()]
            raise TaskNotFoundError(task_id, available_ids)
        return task

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            True if task was deleted successfully

        Raises:
            TaskNotFoundError: If task_id does not exist
        """
        task = self.get_task(task_id)  # Raises TaskNotFoundError if not found
        return self._storage.delete(task_id)

    def toggle_complete(self, task_id: int) -> Task:
        """Toggle task completion status (complete ↔ incomplete).

        Args:
            task_id: Unique task identifier

        Returns:
            Updated Task object with inverted completion status

        Raises:
            TaskNotFoundError: If task_id does not exist
        """
        task = self.get_task(task_id)
        updated_task = replace(task, completed=not task.completed)
        self._storage.save(updated_task)
        return updated_task

    def update_task(
        self, task_id: int, title: str | None = None, description: str | None = None
    ) -> Task:
        """Update task title and/or description.

        Args:
            task_id: Unique task identifier
            title: New title (if provided), must pass validation
            description: New description (if provided), must pass validation

        Returns:
            Updated Task object

        Raises:
            TaskNotFoundError: If task_id does not exist
            ValidationError: If title or description fail validation
        """
        task = self.get_task(task_id)

        new_title = validate_title(title) if title is not None else task.title
        new_desc = (
            validate_description(description)
            if description is not None
            else task.description
        )

        updated_task = replace(task, title=new_title, description=new_desc)
        self._storage.save(updated_task)
        return updated_task
