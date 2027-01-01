"""Calculates how much a user's active subscriptions cost.

All amounts are Decimal numbers, because floating-point numbers cannot represent most
prices exactly. Only the final totals are rounded.
"""

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import Engine, select

from app.database import database_session
from app.models import Category, Subscription

CYCLES_PER_YEAR = {"weekly": 52, "monthly": 12, "quarterly": 4, "yearly": 1}
MONTHS_PER_YEAR = 12
CENT = Decimal("0.01")

# The ID and name of a category, and a currency.
Group = tuple[int | None, str | None, str]


@dataclass(frozen=True)
class ActiveSubscription:
    """The values of an active subscription that the calculation needs."""

    price: Decimal
    currency: str
    billing_cycle: str
    # Both are None for a subscription without a category.
    category_id: int | None = None
    category_name: str | None = None


@dataclass(frozen=True)
class Cost:
    """What one subscription costs, whether it is active or not."""

    monthly: Decimal
    yearly: Decimal


@dataclass(frozen=True)
class Total:
    currency: str
    monthly: Decimal
    yearly: Decimal


@dataclass(frozen=True)
class CategoryTotal:
    category_id: int | None
    category_name: str | None
    currency: str
    monthly: Decimal
    yearly: Decimal


@dataclass(frozen=True)
class Spending:
    active_subscriptions: int
    totals: list[Total]
    categories: list[CategoryTotal]


def read_spending(engine: Engine, user_id: int) -> Spending:
    """Read the user's active subscriptions and calculate what they cost."""
    with database_session(engine) as session:
        rows = session.execute(
            select(
                Subscription.price,
                Subscription.currency,
                Subscription.billing_cycle,
                Subscription.category_id,
                Category.name,
            )
            # An outer join also keeps subscriptions without a category.
            .outerjoin(Category, Subscription.category_id == Category.id)
            .where(Subscription.user_id == user_id, Subscription.status == "active")
        )
        return calculate_spending(ActiveSubscription(*row) for row in rows)


def calculate_cost(price: Decimal, billing_cycle: str) -> Cost:
    """Calculate the cost of one subscription. Both values are rounded separately."""
    exact_yearly = _exact_yearly(price, billing_cycle)
    return Cost(_monthly(exact_yearly), _round(exact_yearly))


def calculate_spending(subscriptions: Iterable[ActiveSubscription]) -> Spending:
    """Add the costs for each currency, and for each category and currency."""
    count = 0
    # Exact yearly amounts. A new entry starts with 0.
    by_currency: defaultdict[str, Decimal] = defaultdict(Decimal)
    by_category: defaultdict[Group, Decimal] = defaultdict(Decimal)
    for item in subscriptions:
        count += 1
        yearly = _exact_yearly(item.price, item.billing_cycle)
        by_currency[item.currency] += yearly
        by_category[item.category_id, item.category_name, item.currency] += yearly

    return Spending(
        active_subscriptions=count,
        totals=[
            Total(currency, _monthly(yearly), _round(yearly))
            for currency, yearly in sorted(by_currency.items())
        ],
        categories=[
            CategoryTotal(*group, _monthly(yearly), _round(yearly))
            for group, yearly in sorted(by_category.items(), key=_category_order)
        ],
    )


def _category_order(item: tuple[Group, Decimal]) -> tuple[bool, str, str]:
    """Sort by name, ignoring capitals, then by currency. No category comes last."""
    (_, name, currency), _ = item
    return name is None, (name or "").lower(), currency


def _exact_yearly(price: Decimal, billing_cycle: str) -> Decimal:
    return price * CYCLES_PER_YEAR[billing_cycle]


def _monthly(exact_yearly: Decimal) -> Decimal:
    return _round(exact_yearly / MONTHS_PER_YEAR)


def _round(amount: Decimal) -> Decimal:
    """Round to two decimals. Exactly half a cent is rounded up."""
    return amount.quantize(CENT, ROUND_HALF_UP)
