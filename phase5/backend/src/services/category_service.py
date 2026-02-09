"""Category management service."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.database import Category
from ..models.schemas import CategoryCreate


class CategoryService:
    """Service for category operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, category_data: CategoryCreate, user_id: UUID) -> Category:
        """Create a new category."""
        category = Category(
            name=category_data.name,
            description=category_data.description,
            color=category_data.color,
            owner_id=user_id,
        )
        self.session.add(category)
        await self.session.commit()
        await self.session.refresh(category)
        return category

    async def get(self, category_id: UUID, user_id: UUID) -> Optional[Category]:
        """Get a category by ID."""
        result = await self.session.execute(
            select(Category).where(
                Category.id == category_id, Category.owner_id == user_id
            )
        )
        return result.scalar_one_or_none()

    async def list(self, user_id: UUID) -> list[Category]:
        """List all categories for a user."""
        result = await self.session.execute(
            select(Category)
            .where(Category.owner_id == user_id)
            .order_by(Category.name)
        )
        return list(result.scalars().all())

    async def update(
        self, category_id: UUID, category_data: CategoryCreate, user_id: UUID
    ) -> Optional[Category]:
        """Update a category."""
        category = await self.get(category_id, user_id)
        if not category:
            return None

        category.name = category_data.name
        category.description = category_data.description
        category.color = category_data.color
        category.updated_at = datetime.utcnow()

        await self.session.commit()
        await self.session.refresh(category)
        return category

    async def delete(self, category_id: UUID, user_id: UUID) -> bool:
        """Delete a category."""
        category = await self.get(category_id, user_id)
        if not category:
            return False

        await self.session.delete(category)
        await self.session.commit()
        return True
