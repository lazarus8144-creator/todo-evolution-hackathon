"""Category management endpoints."""
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...database import get_session
from ...models.schemas import CategoryCreate, CategoryResponse
from ...services.auth_service import get_current_user_dependency
from ...services.category_service import CategoryService

router = APIRouter()


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> CategoryResponse:
    """Create a new category."""
    category_service = CategoryService(session)
    category = await category_service.create(category_data, current_user.id)
    return CategoryResponse.model_validate(category)


@router.get("", response_model=list[CategoryResponse])
async def list_categories(
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> list[CategoryResponse]:
    """List all categories for the current user."""
    category_service = CategoryService(session)
    categories = await category_service.list(current_user.id)
    return [CategoryResponse.model_validate(c) for c in categories]


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> CategoryResponse:
    """Get a specific category."""
    category_service = CategoryService(session)
    category = await category_service.get(category_id, current_user.id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return CategoryResponse.model_validate(category)


@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: UUID,
    category_data: CategoryCreate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> CategoryResponse:
    """Update a category."""
    category_service = CategoryService(session)
    category = await category_service.update(category_id, category_data, current_user.id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
    return CategoryResponse.model_validate(category)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(get_current_user_dependency),
) -> None:
    """Delete a category."""
    category_service = CategoryService(session)
    deleted = await category_service.delete(category_id, current_user.id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )
