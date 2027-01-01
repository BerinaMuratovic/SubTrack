"""Tests the calculation of renewal dates (V2). They do not need PostgreSQL."""

from datetime import date, timedelta

import pytest

from app.services.renewals import add_months, find_next_renewal

ONE_DAY = timedelta(days=1)
MONTHS = {"monthly": 1, "quarterly": 3, "yearly": 12}
all_cycles = pytest.mark.parametrize(
    "billing_cycle", ["weekly", "monthly", "quarterly", "yearly"]
)


def read_dates(*texts: str) -> list[date]:
    return [date.fromisoformat(text) for text in texts]


@pytest.mark.parametrize(
    ("billing_cycle", "dates"),
    [
        (
            "monthly",
            ["2027-01-31", "2027-02-28", "2027-03-31", "2027-04-30", "2027-05-31"],
        ),
        (
            "monthly",
            ["2028-01-31", "2028-02-29", "2028-03-31", "2028-04-30", "2028-05-31"],
        ),
        (
            "quarterly",
            ["2027-11-30", "2028-02-29", "2028-05-30", "2028-08-30", "2028-11-30"],
        ),
        (
            "yearly",
            ["2028-02-29", "2029-02-28", "2030-02-28", "2031-02-28", "2032-02-29"],
        ),
        # An anchor on February 28 stays on the 28th.
        ("monthly", ["2027-02-28", "2027-03-28", "2027-04-28", "2027-05-28"]),
        ("weekly", ["2026-12-28", "2027-01-04", "2027-01-11", "2027-01-18"]),
    ],
    ids=["jan-31", "leap-year", "nov-30", "feb-29", "feb-28", "week"],
)
def test_renewals_follow_the_anchor(billing_cycle: str, dates: list[str]) -> None:
    """Move "today" to the day after each renewal, and expect the next one."""
    anchor, *renewals = read_dates(*dates)

    previous = anchor
    for renewal in renewals:
        assert find_next_renewal(anchor, billing_cycle, previous + ONE_DAY) == renewal
        # On the day of the renewal, the date is still today.
        assert find_next_renewal(anchor, billing_cycle, renewal) == renewal
        previous = renewal


@all_cycles
@pytest.mark.parametrize("days_until_anchor", [0, 1, 400])
def test_anchor_from_today_on_is_the_next_renewal(
    billing_cycle: str, days_until_anchor: int
) -> None:
    today = date(2027, 1, 31)
    anchor = today + timedelta(days=days_until_anchor)

    assert find_next_renewal(anchor, billing_cycle, today) == anchor


@all_cycles
@pytest.mark.parametrize("first_anchor", [date(2027, 1, 25), date(2028, 2, 24)])
def test_result_is_the_first_possible_date(
    billing_cycle: str, first_anchor: date
) -> None:
    """Compare with a simple search that tries n = 0, 1, 2 and so on."""

    def renewal_number(anchor: date, n: int) -> date:
        if billing_cycle == "weekly":
            return anchor + timedelta(days=7 * n)
        return add_months(anchor, MONTHS[billing_cycle] * n)

    for anchor_day in range(8):
        anchor = first_anchor + timedelta(days=anchor_day)
        n = 0
        for day in range(1500):
            today = anchor + timedelta(days=day)
            while renewal_number(anchor, n) < today:
                n += 1
            expected = renewal_number(anchor, n)
            assert find_next_renewal(anchor, billing_cycle, today) == expected


def test_old_anchor_keeps_its_day() -> None:
    anchor = date(2000, 1, 31)

    assert find_next_renewal(anchor, "monthly", date(2100, 2, 1)) == date(2100, 2, 28)
    assert find_next_renewal(anchor, "monthly", date(2100, 3, 1)) == date(2100, 3, 31)
