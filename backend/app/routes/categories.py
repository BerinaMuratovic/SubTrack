"""Handles requests for the user's own categories."""

from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.dependencies import CurrentUser, RecordId, forbid_storing
from app.schemas import CategoryChanges, CategoryInput, CategoryResponse
from app.services import categories
from app.services.categories import CategoryData

NOT_FOUND = {status.HTTP_404_NOT_FOUND: {"description": "Category not found"}}
NAME_EXISTS = {status.HTTP_409_CONFLICT: {"description": "Name already exists"}}

router = APIRouter(prefix="/categories", dependencies=[Depends(forbid_storing)])


@contextmanager
def answer_expected_errors() -> Iterator[None]:
    """Turn the errors of the service into answers."""
    try:
        yield
    except categories.CategoryNotFoundError:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, "This category does not exist."
        ) from None
    except categories.CategoryNameExistsError:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "You already have a category with this name."
        ) from None


@router.get("", response_model=list[CategoryResponse])
def list_categories(user: CurrentUser, request: Request) -> list[CategoryData]:
    """List all own categories."""
    return categories.list_categories(request.app.state.engine, user.id)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=CategoryResponse,
    responses=NAME_EXISTS,
)
def create_category(
    data: CategoryInput, user: CurrentUser, request: Request
) -> CategoryData:
    """Create a category."""
    with answer_expected_errors():
        return categories.create_category(request.app.state.engine, user.id, data.name)


@router.patch(
    "/{category_id}",
    response_model=CategoryResponse,
    responses=NOT_FOUND | NAME_EXISTS,
)
def change_category(
    category_id: RecordId, data: CategoryChanges, user: CurrentUser, request: Request
) -> CategoryData:
    """Rename a category."""
    changes = data.model_dump(exclude_unset=True)
    with answer_expected_errors():
        return categories.change_category(
            request.app.state.engine, user.id, category_id, changes
        )


@router.delete(
    "/{category_id}", status_code=status.HTTP_204_NO_CONTENT, responses=NOT_FOUND
)
def delete_category(category_id: RecordId, user: CurrentUser, request: Request) -> None:
    """Delete a category. Its subscriptions are kept without a category."""
    with answer_expected_errors():
        categories.delete_category(request.app.state.engine, user.id, category_id)
