"""Lists, creates, changes and deletes a user's categories.

Every query contains the user's ID. Another user's category is therefore treated
exactly like a category that does not exist.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from sqlalchemy import Engine, delete, func, select
from sqlalchemy.exc import IntegrityError

from app.database import database_session
from app.models import Category


class CategoryNotFoundError(Exception):
    """The user has no category with this ID."""


class CategoryNameExistsError(Exception):
    """The user already has a category with this name, ignoring capitals."""


@dataclass(frozen=True)
class CategoryData:
    id: int
    name: str


def list_categories(engine: Engine, user_id: int) -> list[CategoryData]:
    """Return the user's categories, sorted by name without regard to capitals."""
    with database_session(engine) as session:
        rows = session.execute(
            select(Category.id, Category.name)
            .where(Category.user_id == user_id)
            .order_by(func.lower(Category.name), Category.id)
        ).all()
    return [CategoryData(row.id, row.name) for row in rows]


def create_category(engine: Engine, user_id: int, name: str) -> CategoryData:
    with _report_duplicate_name(), database_session(engine) as session:
        category = Category(user_id=user_id, name=name)
        session.add(category)
        session.flush()  # Sends the INSERT, so that PostgreSQL chooses the ID.
        return CategoryData(category.id, category.name)


def change_category(
    engine: Engine, user_id: int, category_id: int, changes: dict[str, Any]
) -> CategoryData:
    """Save only the given fields. Without any, the category stays the same."""
    with _report_duplicate_name(), database_session(engine) as session:
        category = session.scalar(
            select(Category)
            .where(Category.id == category_id, Category.user_id == user_id)
            # Nobody else can change or delete the row until this is saved.
            .with_for_update()
        )
        if category is None:
            raise CategoryNotFoundError
        for field, value in changes.items():
            setattr(category, field, value)
        return CategoryData(category.id, category.name)


def delete_category(engine: Engine, user_id: int, category_id: int) -> None:
    """Delete the category. PostgreSQL keeps its subscriptions without a category."""
    with database_session(engine) as session:
        result = session.execute(
            delete(Category).where(
                Category.id == category_id, Category.user_id == user_id
            )
        )
        if result.rowcount == 0:
            raise CategoryNotFoundError


@contextmanager
def _report_duplicate_name() -> Iterator[None]:
    """Let the database decide, because two requests can arrive at the same moment."""
    try:
        yield
    except IntegrityError as error:
        diagnostics = getattr(error.orig, "diag", None)
        constraint = getattr(diagnostics, "constraint_name", None)
        if constraint != "uq_categories_user_id_lower_name":
            raise
        raise CategoryNameExistsError from None
