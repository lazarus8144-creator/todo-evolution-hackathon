"""Task management service."""
from datetime import datetime
from math import ceil
from typing import Optional
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models.database import Category, Reminder, Tag, Task, TaskTag, RecurrenceRule
from ..models.schemas import (
    RecurrenceRuleCreate,
    ReminderCreate,
    TaskCreate,
    TaskFilter,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)


class TaskService:
    """Service for task operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, task_data: TaskCreate, user_id: UUID) -> Task:
        """Create a new task."""
        # Create recurrence rule if provided
        recurrence_rule_id = None
        if task_data.recurrence:
            recurrence_rule = RecurrenceRule(**task_data.recurrence.model_dump())
            self.session.add(recurrence_rule)
            await self.session.flush()
            recurrence_rule_id = recurrence_rule.id

        # Create task
        task = Task(
            title=task_data.title,
            description=task_data.description,
            due_date=task_data.due_date,
            priority=task_data.priority,
            estimated_duration=task_data.estimated_duration,
            category_id=task_data.category_id,
            parent_task_id=task_data.parent_task_id,
            recurrence_rule_id=recurrence_rule_id,
            owner_id=user_id,
        )
        self.session.add(task)
        await self.session.flush()

        # Add tags
        if task_data.tag_ids:
            for tag_id in task_data.tag_ids:
                task_tag = TaskTag(task_id=task.id, tag_id=tag_id)
                self.session.add(task_tag)

        # Add reminders
        for reminder_data in task_data.reminders:
            reminder = Reminder(
                task_id=task.id,
                remind_at=reminder_data.remind_at,
                notification_type=reminder_data.notification_type,
            )
            self.session.add(reminder)

        await self.session.commit()
        await self.session.refresh(task)

        # Load relationships
        return await self.get(task.id, user_id)

    async def get(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """Get a task by ID."""
        result = await self.session.execute(
            select(Task)
            .options(
                selectinload(Task.category),
                selectinload(Task.tags),
                selectinload(Task.reminders),
                selectinload(Task.recurrence_rule),
            )
            .where(Task.id == task_id, Task.owner_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list(self, filters: TaskFilter, user_id: UUID) -> TaskListResponse:
        """List tasks with filtering and pagination."""
        query = (
            select(Task)
            .options(
                selectinload(Task.category),
                selectinload(Task.tags),
                selectinload(Task.reminders),
                selectinload(Task.recurrence_rule),
            )
            .where(Task.owner_id == user_id)
        )

        # Apply filters
        if filters.search:
            search_term = f"%{filters.search}%"
            query = query.where(
                (Task.title.ilike(search_term)) | (Task.description.ilike(search_term))
            )

        if filters.completed is not None:
            query = query.where(Task.completed == filters.completed)

        if filters.priority:
            query = query.where(Task.priority.in_(filters.priority))

        if filters.category_id:
            query = query.where(Task.category_id == filters.category_id)

        if filters.tag_ids:
            query = query.join(TaskTag).where(TaskTag.tag_id.in_(filters.tag_ids))

        if filters.due_date_from:
            query = query.where(Task.due_date >= filters.due_date_from)

        if filters.due_date_to:
            query = query.where(Task.due_date <= filters.due_date_to)

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.session.execute(count_query)
        total = total_result.scalar()

        # Apply sorting
        sort_column = getattr(Task, filters.sort_by, Task.created_at)
        if filters.sort_order == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())

        # Apply pagination
        offset = (filters.page - 1) * filters.page_size
        query = query.offset(offset).limit(filters.page_size)

        # Execute
        result = await self.session.execute(query)
        tasks = result.scalars().all()

        return TaskListResponse(
            items=[TaskResponse.model_validate(t) for t in tasks],
            total=total,
            page=filters.page,
            page_size=filters.page_size,
            pages=ceil(total / filters.page_size) if total > 0 else 0,
        )

    async def update(
        self, task_id: UUID, task_data: TaskUpdate, user_id: UUID
    ) -> Optional[Task]:
        """Update a task."""
        task = await self.get(task_id, user_id)
        if not task:
            return None

        update_data = task_data.model_dump(exclude_unset=True)

        # Handle tag updates separately
        tag_ids = update_data.pop("tag_ids", None)
        if tag_ids is not None:
            # Remove existing tags
            await self.session.execute(
                TaskTag.__table__.delete().where(TaskTag.task_id == task_id)
            )
            # Add new tags
            for tag_id in tag_ids:
                task_tag = TaskTag(task_id=task_id, tag_id=tag_id)
                self.session.add(task_tag)

        # Update other fields
        for key, value in update_data.items():
            setattr(task, key, value)

        task.updated_at = datetime.utcnow()
        await self.session.commit()
        await self.session.refresh(task)

        return await self.get(task_id, user_id)

    async def delete(self, task_id: UUID, user_id: UUID) -> bool:
        """Delete a task."""
        task = await self.get(task_id, user_id)
        if not task:
            return False

        await self.session.delete(task)
        await self.session.commit()
        return True

    async def complete(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """Mark a task as completed."""
        task = await self.get(task_id, user_id)
        if not task:
            return None

        task.completed = True
        task.completed_at = datetime.utcnow()
        task.updated_at = datetime.utcnow()

        await self.session.commit()
        await self.session.refresh(task)

        return await self.get(task_id, user_id)

    async def uncomplete(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """Mark a task as not completed."""
        task = await self.get(task_id, user_id)
        if not task:
            return None

        task.completed = False
        task.completed_at = None
        task.updated_at = datetime.utcnow()

        await self.session.commit()
        await self.session.refresh(task)

        return await self.get(task_id, user_id)
