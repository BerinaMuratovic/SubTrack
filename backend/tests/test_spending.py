"""Tests the calculation of spending (V2). They do not need PostgreSQL."""

from decimal import Decimal

import pytest

from app.services.spending import (
    ActiveSubscription,
    CategoryTotal,
    Cost,
    Spending,
    Total,
    calculate_cost,
    calculate_spending,
)


def subscription(
    price: str,
    billing_cycle: str = "yearly",
    currency: str = "EUR",
    category: tuple[int, str] | tuple[None, None] = (None, None),
) -> ActiveSubscription:
    return ActiveSubscription(Decimal(price), currency, billing_cycle, *category)


def calculate_total(*subscriptions: ActiveSubscription) -> tuple[str, str]:
    """Return the monthly and yearly total of subscriptions with one currency."""
    [total] = calculate_spending(subscriptions).totals
    # A floating-point number would be a mistake, even if it had the same value.
    assert type(total.monthly) is type(total.yearly) is Decimal
    return str(total.monthly), str(total.yearly)


@pytest.mark.parametrize(
    ("billing_cycle", "monthly", "yearly"),
    [
        ("weekly", "43.33", "520.00"),
        ("monthly", "10.00", "120.00"),
        ("quarterly", "3.33", "40.00"),
        ("yearly", "0.83", "10.00"),
    ],
)
def test_every_billing_cycle(billing_cycle: str, monthly: str, yearly: str) -> None:
    assert calculate_total(subscription("10.00", billing_cycle)) == (monthly, yearly)


@pytest.mark.parametrize(
    ("yearly_price", "monthly"),
    [
        ("0.05", "0.00"),  # 0.00416…
        ("0.06", "0.01"),  # exactly 0.005
        ("0.29", "0.02"),  # 0.02416…
        ("0.30", "0.03"),  # exactly 0.025
    ],
)
def test_half_a_cent_is_rounded_up(yearly_price: str, monthly: str) -> None:
    assert calculate_total(subscription(yearly_price)) == (monthly, yearly_price)


def test_amounts_are_added_before_rounding() -> None:
    # Each one alone is rounded to 0.00 per month.
    assert calculate_total(*[subscription("0.05")] * 3) == ("0.01", "0.15")


def test_highest_and_lowest_price_stay_exact() -> None:
    highest = subscription("99999999.99", "weekly")

    assert calculate_total(*[highest] * 1000) == ("433333333290.00", "5199999999480.00")
    assert calculate_total(subscription("0")) == ("0.00", "0.00")


@pytest.mark.parametrize(
    ("price", "billing_cycle", "monthly", "yearly"),
    [
        ("10.00", "weekly", "43.33", "520.00"),
        ("10.00", "monthly", "10.00", "120.00"),
        ("10.00", "quarterly", "3.33", "40.00"),
        ("10.00", "yearly", "0.83", "10.00"),
        ("0.06", "yearly", "0.01", "0.06"),  # exactly 0.005 per month
        ("0.05", "yearly", "0.00", "0.05"),  # 0.00416…
        ("0.00", "weekly", "0.00", "0.00"),
        ("99999999.99", "weekly", "433333333.29", "5199999999.48"),
    ],
)
def test_cost_of_one_subscription(
    price: str, billing_cycle: str, monthly: str, yearly: str
) -> None:
    cost = calculate_cost(Decimal(price), billing_cycle)

    assert type(cost.monthly) is type(cost.yearly) is Decimal
    assert (str(cost.monthly), str(cost.yearly)) == (monthly, yearly)


def test_monthly_cost_does_not_use_the_rounded_yearly_cost() -> None:
    """The backend refuses such a price, but only it shows the difference.

    0.0596 / 12 is 0.00496…, but the rounded 0.06 / 12 would be exactly 0.005.
    """
    cost = calculate_cost(Decimal("0.0596"), "yearly")

    assert cost == Cost(monthly=Decimal("0.00"), yearly=Decimal("0.06"))


def test_example_from_the_requirements() -> None:
    streaming = (1, "Streaming")

    spending = calculate_spending(
        [
            subscription("12.99", "monthly", category=streaming),
            subscription("3.00", "weekly", category=streaming),
            subscription("10.00", "quarterly", "BAM"),
        ]
    )

    bam = Decimal("3.33"), Decimal("40.00")
    eur = Decimal("25.99"), Decimal("311.88")
    assert spending == Spending(
        active_subscriptions=3,
        totals=[Total("BAM", *bam), Total("EUR", *eur)],
        categories=[
            CategoryTotal(1, "Streaming", "EUR", *eur),
            CategoryTotal(None, None, "BAM", *bam),
        ],
    )


def test_order_of_the_groups() -> None:
    spending = calculate_spending(
        [
            subscription("1"),
            subscription("1", category=(1, "work")),
            subscription("1", "yearly", "USD", category=(2, "Music")),
            subscription("1", category=(2, "Music")),
            subscription("1", category=(3, "apps")),
        ]
    )

    groups = [(group.category_name, group.currency) for group in spending.categories]
    assert groups == [
        ("apps", "EUR"),
        ("Music", "EUR"),
        ("Music", "USD"),
        ("work", "EUR"),
        (None, "EUR"),
    ]


def test_no_active_subscriptions() -> None:
    assert calculate_spending([]) == Spending(0, [], [])
