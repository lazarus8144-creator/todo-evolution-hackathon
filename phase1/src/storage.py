"""In-memory storage for tasks.

This module provides dictionary-based storage with O(1) lookups for
fast task operations.

[Task: T-006, T-011, T-012, T-013, T-014, T-015] Storage implementation
"""

from src.models import Task


class Storage:
    """In-memory storage for tasks using dict for O(1) lookups.

    Attributes:
        _tasks: Dictionary mapping task IDs to Task objects (private)
        _next_id: Auto-increment counter for ID generation (private)
    """

    def __init__(self) -> None:
        """Initialize empty storage with starting ID counter."""
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def save(self, task: Task) -> None:
        """Save or update a task in storage.

        Args:
            task: Task object to save (uses task.id as key)
        """
        self._tasks[task.id] = task

    def get(self, task_id: int) -> Task | None:
        """Retrieve a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            Task object if found, None otherwise
        """
        return self._tasks.get(task_id)

    def get_all(self) -> list[Task]:
        """Retrieve all tasks sorted by created_at (newest first).

        Returns:
            List of all tasks, sorted by creation time descending
        """
        tasks = list(self._tasks.values())
        return sorted(tasks, key=lambda t: t.created_at, reverse=True)

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            True if task existed and was deleted, False otherwise
        """
        if task_id in self._tasks:
            del self._tasks[task_id]
            return True
        return False

    def generate_id(self) -> int:
        """Generate next unique task ID.

        Returns:
            Next auto-incrementing integer ID
        """
        current_id = self._next_id
        self._next_id += 1
        return current_id
