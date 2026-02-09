"""Tag management service."""
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.database import Tag
from ..models.schemas import TagCreate


class TagService:
    """Service for tag operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, tag_data: TagCreate, user_id: UUID) -> Tag:
        """Create a new tag."""
        tag = Tag(
            name=tag_data.name,
            color=tag_data.color,
            owner_id=user_id,
        )
        self.session.add(tag)
        await self.session.commit()
        await self.session.refresh(tag)
        return tag

    async def get(self, tag_id: UUID, user_id: UUID) -> Optional[Tag]:
        """Get a tag by ID."""
        result = await self.session.execute(
            select(Tag).where(Tag.id == tag_id, Tag.owner_id == user_id)
        )
        return result.scalar_one_or_none()

    async def list(self, user_id: UUID) -> list[Tag]:
        """List all tags for a user."""
        result = await self.session.execute(
            select(Tag).where(Tag.owner_id == user_id).order_by(Tag.name)
        )
        return list(result.scalars().all())

    async def update(
        self, tag_id: UUID, tag_data: TagCreate, user_id: UUID
    ) -> Optional[Tag]:
        """Update a tag."""
        tag = await self.get(tag_id, user_id)
        if not tag:
            return None

        tag.name = tag_data.name
        tag.color = tag_data.color

        await self.session.commit()
        await self.session.refresh(tag)
        return tag

    async def delete(self, tag_id: UUID, user_id: UUID) -> bool:
        """Delete a tag."""
        tag = await self.get(tag_id, user_id)
        if not tag:
            return False

        await self.session.delete(tag)
        await self.session.commit()
        return True
