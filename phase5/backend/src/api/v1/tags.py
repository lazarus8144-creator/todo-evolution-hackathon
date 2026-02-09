"""Tag management endpoints."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...database import get_session
from ...models.schemas import TagCreate, TagResponse
from ...services.auth_service import get_current_user_dependency
from ...services.tag_service import TagService

router = APIRouter()


@router.post("", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
async def create_tag(
    tag_data: TagCreate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TagResponse:
    """Create a new tag."""
    tag_service = TagService(session)
    tag = await tag_service.create(tag_data, current_user.id)
    return TagResponse.model_validate(tag)


@router.get("", response_model=list[TagResponse])
async def list_tags(
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> list[TagResponse]:
    """List all tags for the current user."""
    tag_service = TagService(session)
    tags = await tag_service.list(current_user.id)
    return [TagResponse.model_validate(t) for t in tags]


@router.get("/{tag_id}", response_model=TagResponse)
async def get_tag(
    tag_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TagResponse:
    """Get a specific tag."""
    tag_service = TagService(session)
    tag = await tag_service.get(tag_id, current_user.id)
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found",
        )
    return TagResponse.model_validate(tag)


@router.patch("/{tag_id}", response_model=TagResponse)
async def update_tag(
    tag_id: UUID,
    tag_data: TagCreate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> TagResponse:
    """Update a tag."""
    tag_service = TagService(session)
    tag = await tag_service.update(tag_id, tag_data, current_user.id)
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found",
        )
    return TagResponse.model_validate(tag)


@router.delete("/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tag(
    tag_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> None:
    """Delete a tag."""
    tag_service = TagService(session)
    deleted = await tag_service.delete(tag_id, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tag not found",
        )
