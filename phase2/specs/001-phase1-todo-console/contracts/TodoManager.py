"""TodoManager Interface Contract

This file defines the public interface for the TodoManager component.
It serves as documentation and a contract for implementation.

Component: TodoManager
Layer: Business Logic (Layer 2)
Responsibilities:
    - Orchestrate task operations (CRUD)
    - Validate inputs via Validators
    - Raise structured exceptions (TaskNotFoundError, ValidationError)
    - Manage interaction between CLI and Storage

Dependencies:
    - Storage (data layer, injected)
    - Task (data model)
    - Validators (validation functions)

Design Pattern: Service class with dependency injection
"""

from datetime import datetime
from typing import Protocol

from models import Task, TaskNotFoundError, ValidationError
from storage import Storage


class TodoManagerProtocol(Protocol):
    """Protocol defining the TodoManager interface.

    This protocol can be used for type checking and testing
    (e.g., creating mock implementations).
    """

    def add_task(self, title: str, description: str = "") -> Task:
        """Create a new task with validated inputs.

        Workflow:
            1. Validate title via validators.validate_title()
            2. Validate description via validators.validate_description()
            3. Generate unique ID via storage.generate_id()
            4. Create Task with ID, title, description, completed=False, created_at=now
            5. Save task via storage.save()
            6. Return created Task object

        Args:
            title: Task title (1-200 characters, required, non-empty)
            description: Task description (max 1000 characters, optional, default="")

        Returns:
            Created Task object with assigned ID and creation timestamp

        Raises:
            ValidationError: If title is empty, whitespace-only, or exceeds 200 characters
            ValidationError: If description exceeds 1000 characters (after truncation warning)

        Example:
            >>> manager = TodoManager(storage)
            >>> task = manager.add_task("Buy milk", "At the grocery store")
            >>> print(task)
            Task(id=1, title="Buy milk", description="At the grocery store",
                 completed=False, created_at=datetime(2026, 1, 2, 14, 30, 0))

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        ...

    def get_all_tasks(self) -> list[Task]:
        """Retrieve all tasks sorted by creation time (newest first).

        Workflow:
            1. Retrieve all tasks from storage via storage.get_all()
            2. Sort by created_at descending (newest first)
            3. Return sorted list

        Returns:
            List of all tasks ordered by created_at (newest first)
            Empty list if no tasks exist

        Raises:
            None (never raises exceptions, returns empty list if no tasks)

        Example:
            >>> tasks = manager.get_all_tasks()
            >>> for task in tasks:
            ...     print(task)
            Task(id=3, title="Buy milk", ...)       # Created 3rd (newest)
            Task(id=2, title="Call mom", ...)       # Created 2nd
            Task(id=1, title="Finish project", ...) # Created 1st (oldest)

        Time Complexity: O(n log n) where n = number of tasks (sorting)
        Space Complexity: O(n) (list of tasks)
        """
        ...

    def get_task(self, task_id: int) -> Task:
        """Retrieve a single task by ID.

        Workflow:
            1. Retrieve task from storage via storage.get(task_id)
            2. If task is None, collect available IDs and raise TaskNotFoundError
            3. Return task object

        Args:
            task_id: Unique task identifier (positive integer)

        Returns:
            Task object with matching ID

        Raises:
            TaskNotFoundError: If task_id does not exist in storage
                Includes task_id and list of available IDs for helpful error message

        Example:
            >>> task = manager.get_task(1)
            >>> print(task.title)
            "Buy milk"

            >>> try:
            ...     task = manager.get_task(99)
            ... except TaskNotFoundError as e:
            ...     print(f"Task {e.task_id} not found. Available: {e.available_ids}")
            Task 99 not found. Available: [1, 2, 3, 5, 8]

        Time Complexity: O(1) for retrieval, O(n) for error case (collecting IDs)
        Space Complexity: O(1) for retrieval, O(n) for error case (available IDs list)
        """
        ...

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None
    ) -> Task:
        """Update task title and/or description.

        Workflow:
            1. Retrieve existing task via storage.get(task_id)
            2. If task is None, raise TaskNotFoundError
            3. Validate new title if provided
            4. Validate new description if provided
            5. Create new Task with updated fields (copy-on-update pattern)
            6. Save updated task via storage.save()
            7. Return updated task object

        Args:
            task_id: Unique task identifier (positive integer)
            title: New title (if provided), must pass validation (1-200 chars, non-empty)
            description: New description (if provided), must pass validation (max 1000 chars)

        Returns:
            Updated Task object with new title/description, same ID and created_at

        Raises:
            TaskNotFoundError: If task_id does not exist in storage
            ValidationError: If title or description fail validation

        Note:
            - At least one of title or description must be provided (both None is allowed but no-op)
            - Omitted fields retain their original values
            - Task is immutable, so a new Task instance is created and saved

        Example:
            >>> updated = manager.update_task(1, title="Buy groceries at Whole Foods")
            >>> print(updated.title)
            "Buy groceries at Whole Foods"
            >>> print(updated.id)  # Same ID
            1

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        ...

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID.

        Workflow:
            1. Verify task exists via storage.get(task_id)
            2. If task is None, raise TaskNotFoundError
            3. Delete task via storage.delete(task_id)
            4. Return True (success)

        Args:
            task_id: Unique task identifier (positive integer)

        Returns:
            True if task was successfully deleted

        Raises:
            TaskNotFoundError: If task_id does not exist in storage

        Note:
            - Deleted task IDs are never reused (ID counter never decrements)
            - Deletion is permanent (no undo in Phase I)

        Example:
            >>> success = manager.delete_task(1)
            >>> print(success)
            True

            >>> try:
            ...     manager.delete_task(1)  # Already deleted
            ... except TaskNotFoundError:
            ...     print("Task not found")
            Task not found

        Time Complexity: O(1) for deletion, O(n) for error case (collecting IDs)
        Space Complexity: O(1) for deletion, O(n) for error case (available IDs list)
        """
        ...

    def toggle_complete(self, task_id: int) -> Task:
        """Toggle task completion status (complete ↔ incomplete).

        Workflow:
            1. Retrieve task via storage.get(task_id)
            2. If task is None, raise TaskNotFoundError
            3. Create new Task with inverted completed status (copy-on-update)
            4. Save updated task via storage.save()
            5. Return updated task object

        Args:
            task_id: Unique task identifier (positive integer)

        Returns:
            Updated Task object with inverted completion status

        Raises:
            TaskNotFoundError: If task_id does not exist in storage

        Example:
            >>> task = manager.get_task(1)
            >>> print(task.completed)
            False

            >>> updated = manager.toggle_complete(1)
            >>> print(updated.completed)
            True

            >>> updated_again = manager.toggle_complete(1)
            >>> print(updated_again.completed)
            False

        Time Complexity: O(1)
        Space Complexity: O(1)
        """
        ...


# === Implementation Template ===

class TodoManager:
    """Orchestrates task operations with validation and error handling.

    This class implements the TodoManagerProtocol and provides the
    business logic layer for task management operations.

    Attributes:
        _storage: Storage instance for task persistence (injected dependency)

    Design Notes:
        - All validation delegated to validators module (pure functions)
        - All data access delegated to Storage (data layer)
        - No direct I/O (console output/input handled by CLI layer)
        - All exceptions propagate to CLI layer for user-friendly display
    """

    def __init__(self, storage: Storage) -> None:
        """Initialize TodoManager with storage dependency.

        Args:
            storage: Storage instance for task persistence (injected)

        Example:
            >>> storage = Storage()
            >>> manager = TodoManager(storage)
        """
        self._storage = storage

    def add_task(self, title: str, description: str = "") -> Task:
        """Create a new task with validated inputs.

        See TodoManagerProtocol.add_task for full documentation.
        """
        # Implementation delegated to actual code generation
        raise NotImplementedError("To be implemented")

    def get_all_tasks(self) -> list[Task]:
        """Retrieve all tasks sorted by creation time (newest first).

        See TodoManagerProtocol.get_all_tasks for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def get_task(self, task_id: int) -> Task:
        """Retrieve a single task by ID.

        See TodoManagerProtocol.get_task for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def update_task(
        self,
        task_id: int,
        title: str | None = None,
        description: str | None = None
    ) -> Task:
        """Update task title and/or description.

        See TodoManagerProtocol.update_task for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def delete_task(self, task_id: int) -> bool:
        """Delete a task by ID.

        See TodoManagerProtocol.delete_task for full documentation.
        """
        raise NotImplementedError("To be implemented")

    def toggle_complete(self, task_id: int) -> Task:
        """Toggle task completion status (complete ↔ incomplete).

        See TodoManagerProtocol.toggle_complete for full documentation.
        """
        raise NotImplementedError("To be implemented")


# === Type Checking Helper ===

def _check_protocol_compliance() -> None:
    """Static type checking helper to verify TodoManager implements protocol.

    This function is never called at runtime, only used by type checkers.
    """
    def _check(manager: TodoManagerProtocol) -> None:
        pass

    storage = Storage()
    manager = TodoManager(storage)
    _check(manager)  # Type checker verifies TodoManager matches protocol
