"""Lists, creates, changes and deletes a user's subscriptions.

Every query contains the user's ID. Another user's record is therefore treated exactly
like a record that does not exist.
"""

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Engine, delete, select
from sqlalchemy.orm import Session

from app.database import database_session
from app.models import Category, Subscription
from app.services.categories import CategoryNotFoundError
from app.services.renewals import find_next_renewal
from app.services.spending import calculate_cost


class SubscriptionNotFoundError(Exception):
    """The user has no subscription with this ID."""


class RenewalDateMissingError(Exception):
    """An active subscription needs a renewal date."""


@dataclass(frozen=True)
class SubscriptionData:
    id: int
    service_name: str
    category_id: int | None
    price: Decimal
    # Calculated from the price, also for paused and cancelled subscriptions.
    monthly_cost: Decimal
    yearly_cost: Decimal
    currency: str
    billing_cycle: str
    # The anchor that the user entered.
    renewal_date: date | None
    # Calculated from the anchor, and only for active subscriptions.
    next_renewal_date: date | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime


def list_subscriptions(
    engine: Engine, user_id: int, today: date
) -> list[SubscriptionData]:
    """Return active subscriptions by next renewal, then the others."""
    with database_session(engine) as session:
        rows = session.scalars(
            select(Subscription).where(Subscription.user_id == user_id)
        )
        subscriptions = [_describe(row, today) for row in rows]
    return sorted(subscriptions, key=_list_order)


def find_subscription(
    engine: Engine, user_id: int, subscription_id: int, today: date
) -> SubscriptionData:
    with database_session(engine) as session:
        subscription = session.scalar(
            select(Subscription).where(
                Subscription.id == subscription_id, Subscription.user_id == user_id
            )
        )
        if subscription is None:
            raise SubscriptionNotFoundError
        return _describe(subscription, today)


def create_subscription(
    engine: Engine, user_id: int, values: dict[str, Any], today: date
) -> SubscriptionData:
    with database_session(engine) as session:
        _protect_category(session, user_id, values.get("category_id"))
        subscription = Subscription(user_id=user_id)
        _set_values(subscription, values)
        session.add(subscription)
        session.flush()  # Sends the INSERT, so that PostgreSQL chooses the ID.
        return _describe(subscription, today)


def change_subscription(
    engine: Engine,
    user_id: int,
    subscription_id: int,
    changes: dict[str, Any],
    today: date,
) -> SubscriptionData:
    """Save only the given fields. Without any, the subscription stays the same."""
    with database_session(engine) as session:
        # Checked before the category, so that another user's subscription is always
        # "not found", even if the category is wrong too. This locks nothing.
        own_id = session.scalar(
            select(Subscription.id).where(
                Subscription.id == subscription_id, Subscription.user_id == user_id
            )
        )
        if own_id is None:
            raise SubscriptionNotFoundError
        # The category is locked first, because deleting a category also locks it
        # before its subscriptions. Otherwise, both could wait for each other.
        _protect_category(session, user_id, changes.get("category_id"))
        subscription = session.scalar(
            select(Subscription)
            .where(Subscription.id == subscription_id, Subscription.user_id == user_id)
            # Nobody else can change or delete the row until this is saved.
            .with_for_update()
        )
        # It may have been deleted since the first check.
        if subscription is None:
            raise SubscriptionNotFoundError
        _set_values(subscription, changes)
        session.flush()  # Sends the UPDATE, so that updated_at is current.
        return _describe(subscription, today)


def delete_subscription(engine: Engine, user_id: int, subscription_id: int) -> None:
    """Delete it. PostgreSQL also deletes its reminder connections and history."""
    with database_session(engine) as session:
        result = session.execute(
            delete(Subscription).where(
                Subscription.id == subscription_id, Subscription.user_id == user_id
            )
        )
        if result.rowcount == 0:
            raise SubscriptionNotFoundError


def _protect_category(session: Session, user_id: int, category_id: int | None) -> None:
    """Check that the user owns the category, and keep it until this is saved."""
    if category_id is None:
        return
    found = session.scalar(
        select(Category.id)
        .where(Category.id == category_id, Category.user_id == user_id)
        # Only prevents deleting the category. Others can still read and use it.
        .with_for_update(read=True, key_share=True)
    )
    if found is None:
        raise CategoryNotFoundError


def _set_values(subscription: Subscription, values: dict[str, Any]) -> None:
    """Set the given fields, then check the old and new values together."""
    for field, value in values.items():
        column = "next_renewal_date" if field == "renewal_date" else field
        setattr(subscription, column, value)
    if subscription.status == "active" and subscription.next_renewal_date is None:
        raise RenewalDateMissingError


def _describe(subscription: Subscription, today: date) -> SubscriptionData:
    """Copy the row and add the calculated values. The stored row is not changed."""
    anchor = subscription.next_renewal_date
    next_renewal = None
    if subscription.status == "active" and anchor is not None:
        next_renewal = find_next_renewal(anchor, subscription.billing_cycle, today)
    cost = calculate_cost(subscription.price, subscription.billing_cycle)
    return SubscriptionData(
        id=subscription.id,
        service_name=subscription.service_name,
        category_id=subscription.category_id,
        price=subscription.price,
        monthly_cost=cost.monthly,
        yearly_cost=cost.yearly,
        currency=subscription.currency,
        billing_cycle=subscription.billing_cycle,
        renewal_date=anchor,
        next_renewal_date=next_renewal,
        status=subscription.status,
        notes=subscription.notes,
        created_at=subscription.created_at,
        updated_at=subscription.updated_at,
    )


def _list_order(subscription: SubscriptionData) -> tuple[bool, date, str, int]:
    """Subscriptions without a next renewal come last."""
    next_renewal = subscription.next_renewal_date
    return (
        next_renewal is None,
        next_renewal or date.max,
        subscription.service_name.lower(),
        subscription.id,
    )
