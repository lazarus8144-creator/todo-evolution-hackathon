"""
SP-T022, SP-T025, SP-T026: Task service - Business logic for task operations

Implements CRUD operations with multi-tenant isolation and validation.
All methods enforce user_id filtering to ensure users only access their own tasks.
"""

from typing import Optional
from datetime import datetime
from sqlmodel import Session, select

from src.models.database import Task
from src.services.exceptions import ValidationError


class TaskService:
    """
    Business logic service for task management.

    All methods require user_id parameter to enforce multi-tenant isolation.
    Validation rules are enforced at this layer per constitutional principles.
    """

    @staticmethod
    def create_task(
        db: Session,
        user_id: str,
        title: str,
        description: Optional[str] = None,
    ) -> Task:
        """
        Create a new task for the authenticated user.

        SP-T022: Core task creation logic
        SP-T025: Title validation (1-500 chars)
        SP-T026: Description validation (max 2000 chars)

        Args:
            db: Database session
            user_id: Authenticated user's ID from JWT
            title: Task title (required)
            description: Task description (optional)

        Returns:
            Task: Created task object

        Raises:
            ValidationError: If validation rules are violated
        """
        # SP-T025: Title validation
        if not title or len(title.strip()) == 0:
            raise ValidationError(
                message="Title is required and must not be empty",
                details={"title": "Title cannot be empty"},
            )

        if len(title) > 500:
            raise ValidationError(
                message="Title exceeds maximum length",
                details={"title": "Title must not exceed 500 characters"},
            )

        # SP-T026: Description validation
        if description is not None and len(description) > 2000:
            raise ValidationError(
                message="Description exceeds maximum length",
                details={"description": "Description must not exceed 2000 characters"},
            )

        # Create task with user_id association (multi-tenant isolation)
        task = Task(
            user_id=user_id,
            title=title.strip(),
            description=description.strip() if description else None,
            completed=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )

        # Persist to database
        db.add(task)
        db.commit()
        db.refresh(task)

        return task

    @staticmethod
    def get_tasks(
        db: Session,
        user_id: str,
        page: int = 1,
        page_size: int = 20,
        completed_filter: Optional[bool] = None,
    ) -> tuple[list[Task], int]:
        """
        Retrieve paginated tasks for the authenticated user.

        SP-T032: Core task retrieval logic with user_id filtering
        SP-T033: Pagination implementation (offset calculation, total count)

        Args:
            db: Database session
            user_id: Authenticated user's ID from JWT
            page: Page number (1-indexed, default: 1)
            page_size: Number of tasks per page (default: 20, max: 100)
            completed_filter: Optional filter by completion status (None = all tasks)

        Returns:
            tuple: (list of tasks, total count)

        Note:
            Multi-tenant isolation enforced via user_id filtering.
            All queries MUST include user_id filter.
        """
        # Build base query with user_id filter (CRITICAL for multi-tenancy)
        query = select(Task).where(Task.user_id == user_id)

        # Apply completed status filter if specified
        if completed_filter is not None:
            query = query.where(Task.completed == completed_filter)

        # Get total count (before pagination)
        count_query = select(Task).where(Task.user_id == user_id)
        if completed_filter is not None:
            count_query = count_query.where(Task.completed == completed_filter)

        total_count = len(db.exec(count_query).all())

        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        # Order by creation date (newest first)
        query = query.order_by(Task.created_at.desc())

        # Execute query
        tasks = db.exec(query).all()

        return tasks, total_count

    @staticmethod
    def get_task_by_id(
        db: Session,
        user_id: str,
        task_id: int,
    ) -> Task:
        """
        Retrieve a specific task by ID for the authenticated user.

        SP-T049: Core get-by-id logic with user_id filtering
        SP-T050: TaskNotFoundError when task doesn't exist or not owned

        Args:
            db: Database session
            user_id: Authenticated user's ID from JWT
            task_id: Task identifier

        Returns:
            Task: The requested task

        Raises:
            TaskNotFoundError: If task doesn't exist or doesn't belong to user

        Note:
            For security, we don't distinguish between non-existent tasks
            and tasks owned by other users (both return 404).
        """
        from src.services.exceptions import TaskNotFoundError

        # Query with user_id filter (CRITICAL for multi-tenancy)
        query = select(Task).where(Task.id == task_id, Task.user_id == user_id)
        task = db.exec(query).first()

        if not task:
            raise TaskNotFoundError(task_id)

        return task

    @staticmethod
    def update_task(
        db: Session,
        user_id: str,
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        completed: Optional[bool] = None,
    ) -> Task:
        """
        Update an existing task for the authenticated user.

        SP-T059: Core update logic with ownership verification
        SP-T060: ForbiddenError when task exists but not owned
        SP-T061: Validate at least one field provided
        SP-T062: Update updated_at timestamp

        Args:
            db: Database session
            user_id: Authenticated user's ID from JWT
            task_id: Task identifier
            title: Updated title (optional)
            description: Updated description (optional)
            completed: Updated completion status (optional)

        Returns:
            Task: Updated task object

        Raises:
            TaskNotFoundError: If task doesn't exist
            ForbiddenError: If task exists but doesn't belong to user
            ValidationError: If no fields provided or validation fails

        Note:
            This is a partial update - only provided fields are updated.
        """
        from src.services.exceptions import TaskNotFoundError, ForbiddenError

        # SP-T061: Validate at least one field provided
        if title is None and description is None and completed is None:
            raise ValidationError(
                message="At least one field must be provided for update",
                details={"update": "No fields to update"},
            )

        # First check if task exists at all
        query = select(Task).where(Task.id == task_id)
        task = db.exec(query).first()

        if not task:
            raise TaskNotFoundError(task_id)

        # SP-T060: Check ownership - raise ForbiddenError if not owned
        if task.user_id != user_id:
            raise ForbiddenError("You do not have permission to update this task")

        # Update fields if provided
        if title is not None:
            # Validate title
            if len(title.strip()) == 0:
                raise ValidationError(
                    message="Title cannot be empty",
                    details={"title": "Title must not be empty"},
                )
            if len(title) > 500:
                raise ValidationError(
                    message="Title exceeds maximum length",
                    details={"title": "Title must not exceed 500 characters"},
                )
            task.title = title.strip()

        if description is not None:
            # Validate description
            if len(description) > 2000:
                raise ValidationError(
                    message="Description exceeds maximum length",
                    details={"description": "Description must not exceed 2000 characters"},
                )
            task.description = description.strip() if description else None

        if completed is not None:
            task.completed = completed

        # SP-T062: Update timestamp
        task.updated_at = datetime.utcnow()

        # Persist changes
        db.add(task)
        db.commit()
        db.refresh(task)

        return task

    @staticmethod
    def delete_task(
        db: Session,
        user_id: str,
        task_id: int,
    ) -> None:
        """
        Delete a task for the authenticated user.

        SP-T070: Core delete logic with ownership verification
        SP-T071: ForbiddenError when task exists but not owned
        SP-T072: Hard delete (permanent removal)

        Args:
            db: Database session
            user_id: Authenticated user's ID from JWT
            task_id: Task identifier

        Returns:
            None

        Raises:
            TaskNotFoundError: If task doesn't exist
            ForbiddenError: If task exists but doesn't belong to user

        Note:
            This is a hard delete (permanent removal).
            Deleted tasks cannot be recovered.
        """
        from src.services.exceptions import TaskNotFoundError, ForbiddenError

        # First check if task exists at all
        query = select(Task).where(Task.id == task_id)
        task = db.exec(query).first()

        if not task:
            raise TaskNotFoundError(task_id)

        # SP-T071: Check ownership - raise ForbiddenError if not owned
        if task.user_id != user_id:
            raise ForbiddenError("You do not have permission to delete this task")

        # SP-T072: Hard delete (permanent removal)
        db.delete(task)
        db.commit()

    # Additional methods for US6 (filtering) are already implemented in get_tasks()
    # The completed_filter parameter enables US6 functionality
