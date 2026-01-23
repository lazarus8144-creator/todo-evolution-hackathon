"""Storage Interface Contract

This file defines the public interface for the Storage component.

Component: Storage
Layer: Data (Layer 3)
Responsibilities:
    - Store tasks in memory using dict for O(1) lookups
    - Provide CRUD operations (Create, Read, Update, Delete)
    - Generate unique auto-incrementing task IDs
    - Maintain ID sequence (never reuse deleted IDs)

Dependencies: Task (data model)

Design Pattern: Service class with encapsulated state
"""

from typing import Protocol

from models import Task


class StorageProtocol(Protocol):
    """Protocol defining the Storage interface."""

    def save(self, task: Task) -> None:
        """Save or update a task in storage.

        Args:
            task: Task object to save (uses task.id as key)

        Behavior:
            - If task.id already exists: replaces existing task (update)
            - If task.id is new: adds task to storage (create)

        Raises:
            None (never raises exceptions)

        Example:
            >>> task = Task(id=1, title="Buy milk", ...)
            >>> storage.save(task)  # Creates new entry
            >>> updated_task = replace(task, title="Buy groceries")
            >>> storage.save(updated_task)  # Updates existing entry

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        ...

    def get(self, task_id: int) -> Task | None:
        """Retrieve a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            Task object if found, None if task_id doesn't exist

        Raises:
            None (returns None instead of raising exception)

        Example:
            >>> task = storage.get(1)
            >>> if task is not None:
            ...     print(task.title)
            "Buy milk"

            >>> task = storage.get(99)  # Non-existent ID
            >>> print(task)
            None

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        ...

    def get_all(self) -> list[Task]:
        """Retrieve all tasks sorted by created_at (newest first).

        Returns:
            List of all tasks, sorted by creation time descending
            Empty list if no tasks exist

        Raises:
            None (returns empty list if no tasks)

        Example:
            >>> tasks = storage.get_all()
            >>> for task in tasks:
            ...     print(f"{task.id}: {task.title}")
            3: Buy milk       # Created 3rd (newest)
            2: Call mom       # Created 2nd
            1: Finish project # Created 1st (oldest)

        Time Complexity: O(n log n) where n = number of tasks (sorting)
        Space Complexity: O(n) (creates list from dict values)
        """
        ...

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID.

        Args:
            task_id: Unique task identifier

        Returns:
            True if task existed and was deleted
            False if task_id didn't exist

        Raises:
            None (returns False instead of raising exception)

        Note:
            Deleted task IDs are never reused (ID counter only increments)

        Example:
            >>> success = storage.delete(1)
            >>> print(success)
            True

            >>> success = storage.delete(99)  # Non-existent ID
            >>> print(success)
            False

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        ...

    def generate_id(self) -> int:
        """Generate next unique task ID.

        Returns:
            Next auto-incrementing integer ID (1, 2, 3, ...)

        Raises:
            None (never raises exceptions)

        Behavior:
            - IDs start at 1 and increment by 1 for each call
            - IDs are never reused, even after deletion
            - Thread-safe for single-threaded application (no locking needed)

        Example:
            >>> id1 = storage.generate_id()
            >>> print(id1)
            1
            >>> id2 = storage.generate_id()
            >>> print(id2)
            2

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        ...


# === Implementation Template ===

class Storage:
    """In-memory storage for tasks using dict for O(1) lookups.

    Attributes:
        _tasks: Dictionary mapping task IDs to Task objects (private)
        _next_id: Auto-increment counter for ID generation (private)

    Design Notes:
        - Uses dict for O(1) lookups (meets <100ms performance requirement)
        - Private attributes prevent direct external modification
        - Sorting done on retrieval (get_all), not on insertion
        - ID counter never decrements (deleted IDs not reused)
    """

    def __init__(self) -> None:
        """Initialize empty storage with starting ID counter.

        Example:
            >>> storage = Storage()
            >>> len(storage.get_all())
            0
        """
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def save(self, task: Task) -> None:
        """Save or update a task in storage.

        See StorageProtocol.save for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def get(self, task_id: int) -> Task | None:
        """Retrieve a task by ID.

        See StorageProtocol.get for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def get_all(self) -> list[Task]:
        """Retrieve all tasks sorted by created_at (newest first).

        See StorageProtocol.get_all for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def delete(self, task_id: int) -> bool:
        """Delete a task by ID.

        See StorageProtocol.delete for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def generate_id(self) -> int:
        """Generate next unique task ID.

        See StorageProtocol.generate_id for full documentation.
        """
        raise NotImplementedError("To be implemented")


# === Type Checking Helper ===

def _check_protocol_compliance() -> None:
    """Static type checking helper."""
    def _check(storage: StorageProtocol) -> None:
        pass

    storage = Storage()
    _check(storage)
