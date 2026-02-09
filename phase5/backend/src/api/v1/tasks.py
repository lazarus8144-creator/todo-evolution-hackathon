"""Task management endpoints."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...database import get_session
from ...models.schemas import (
    TaskCreate,
    TaskFilter,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)
from ...services.auth_service import get_current_user_dependency
from ...services.task_service import TaskService

router = APIRouter()


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TaskResponse:
    """Create a new task."""
    task_service = TaskService(session)
    task = await task_service.create(task_data, current_user.id)
    return TaskResponse.model_validate(task)


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    search: str | None = Query(default=None),
    completed: bool | None = Query(default=None),
    priority: list[str] | None = Query(default=None),
    category_id: UUID | None = Query(default=None),
    tag_ids: list[UUID] | None = Query(default=None),
    due_date_from: str | None = Query(default=None),
    due_date_to: str | None = Query(default=None),
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TaskListResponse:
    """List tasks with filtering, sorting, and pagination."""
    task_service = TaskService(session)
    filters = TaskFilter(
        search=search,
        completed=completed,
        priority=priority,
        category_id=category_id,
        tag_ids=tag_ids,
        due_date_from=due_date_from,
        due_date_to=due_date_to,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    result = await task_service.list(filters, current_user.id)
    return result


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TaskResponse:
    """Get a specific task."""
    task_service = TaskService(session)
    task = await task_service.get(task_id, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return TaskResponse.model_validate(task)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TaskResponse:
    """Update a task."""
    task_service = TaskService(session)
    task = await task_service.update(task_id, task_data, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return TaskResponse.model_validate(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> None:
    """Delete a task."""
    task_service = TaskService(session)
    deleted = await task_service.delete(task_id, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )


@router.post("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TaskResponse:
    """Mark a task as completed."""
    task_service = TaskService(session)
    task = await task_service.complete(task_id, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return TaskResponse.model_validate(task)


@router.post("/{task_id}/uncomplete", response_model=TaskResponse)
async def uncomplete_task(
    task_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TaskResponse:
    """Mark a task as not completed."""
    task_service = TaskService(session)
    task = await task_service.uncomplete(task_id, current_user.id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return TaskResponse.model_validate(task)
