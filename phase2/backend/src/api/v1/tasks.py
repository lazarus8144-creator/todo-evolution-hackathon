"""
SP-T023: Task API endpoints

Implements RESTful endpoints for task management under /api/v1/tasks.
All endpoints require JWT authentication via get_current_user dependency.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlmodel import Session
from math import ceil

from src.api.dependencies import get_db, get_current_user
from src.models.schemas import (
    TaskCreateRequest,
    TaskUpdateRequest,
    TaskResponse,
    TaskListResponse,
    PaginationMetadata,
)
from src.services.task_service import TaskService

# Create API router for task endpoints
router = APIRouter()


# SP-T023: Create task endpoint (User Story 1)
@router.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Create a new task for the authenticated user with title and optional description",
)
async def create_task(
    task_data: TaskCreateRequest,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskResponse:
    """
    Create a new task.

    **Authentication**: Required (JWT Bearer token)

    **Request Body**:
    - title: Task title (required, 1-500 characters)
    - description: Task description (optional, max 2000 characters)

    **Response**: Created task object with auto-generated ID and timestamps

    **Errors**:
    - 401: Missing or invalid authentication token
    - 400: Validation error (missing title, title too long, description too long)
    """
    task = TaskService.create_task(
        db=db,
        user_id=user_id,
        title=task_data.title,
        description=task_data.description,
    )

    return TaskResponse.model_validate(task)


# SP-T034-T036: List tasks endpoint (User Story 2)
@router.get(
    "/tasks",
    response_model=TaskListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all tasks for authenticated user",
    description="Retrieve paginated list of tasks with optional filtering by completion status",
)
async def list_tasks(
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(
        default=20, ge=1, le=100, description="Number of tasks per page (max 100)"
    ),
    completed: Optional[bool] = Query(
        default=None, description="Filter by completion status (true/false/null for all)"
    ),
) -> TaskListResponse:
    """
    List tasks for the authenticated user.

    **Authentication**: Required (JWT Bearer token)

    **Query Parameters**:
    - page: Page number (default: 1, minimum: 1)
    - page_size: Items per page (default: 20, min: 1, max: 100)
    - completed: Filter by completion status (optional)

    **Response**: List of tasks with pagination metadata

    **Errors**:
    - 401: Missing or invalid authentication token
    - 400: Invalid query parameters
    """
    # SP-T032-T033: Get tasks with pagination
    tasks, total_count = TaskService.get_tasks(
        db=db,
        user_id=user_id,
        page=page,
        page_size=page_size,
        completed_filter=completed,
    )

    # Calculate total pages
    total_pages = ceil(total_count / page_size) if total_count > 0 else 0

    # Build response with pagination metadata
    return TaskListResponse(
        tasks=[TaskResponse.model_validate(task) for task in tasks],
        pagination=PaginationMetadata(
            total_count=total_count,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        ),
    )


# SP-T051: Get single task endpoint (User Story 3)
@router.get(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a specific task",
    description="Retrieve a specific task by ID for the authenticated user",
)
async def get_task(
    task_id: int,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskResponse:
    """
    Get a specific task by ID.

    **Authentication**: Required (JWT Bearer token)

    **Path Parameters**:
    - task_id: Task identifier

    **Response**: Task object with all details

    **Errors**:
    - 401: Missing or invalid authentication token
    - 404: Task not found or doesn't belong to authenticated user
    """
    task = TaskService.get_task_by_id(
        db=db,
        user_id=user_id,
        task_id=task_id,
    )

    return TaskResponse.model_validate(task)


# SP-T063: Update task endpoint (User Story 4)
@router.patch(
    "/tasks/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update a task",
    description="Update an existing task (partial update - all fields optional)",
)
async def update_task(
    task_id: int,
    update_data: TaskUpdateRequest,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> TaskResponse:
    """
    Update an existing task.

    **Authentication**: Required (JWT Bearer token)

    **Path Parameters**:
    - task_id: Task identifier

    **Request Body** (all fields optional, at least one required):
    - title: Updated title (1-500 characters)
    - description: Updated description (max 2000 characters)
    - completed: Updated completion status

    **Response**: Updated task object with modified timestamp

    **Errors**:
    - 401: Missing or invalid authentication token
    - 403: Task belongs to another user
    - 404: Task not found
    - 400: No fields provided or validation failure
    """
    task = TaskService.update_task(
        db=db,
        user_id=user_id,
        task_id=task_id,
        title=update_data.title,
        description=update_data.description,
        completed=update_data.completed,
    )

    return TaskResponse.model_validate(task)


# SP-T073: Delete task endpoint (User Story 5)
@router.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a task",
    description="Delete a task permanently",
)
async def delete_task(
    task_id: int,
    user_id: str = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """
    Delete a task permanently.

    **Authentication**: Required (JWT Bearer token)

    **Path Parameters**:
    - task_id: Task identifier

    **Response**: No content (204)

    **Errors**:
    - 401: Missing or invalid authentication token
    - 403: Task belongs to another user
    - 404: Task not found

    **Note**: This is a permanent deletion. Deleted tasks cannot be recovered.
    """
    TaskService.delete_task(
        db=db,
        user_id=user_id,
        task_id=task_id,
    )

    # No return value - FastAPI will return 204 No Content automatically
