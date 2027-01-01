"""Calculates when a subscription renews next. This needs no database."""

from calendar import monthrange
from datetime import date, timedelta

DAYS_PER_WEEK = 7
MONTHS_PER_CYCLE = {"monthly": 1, "quarterly": 3, "yearly": 12}


def find_next_renewal(anchor: date, billing_cycle: str, today: date) -> date:
    """Return the first renewal date that is today or later.

    The anchor is the date that the user entered. Every result is calculated directly
    from it, so a short month does not change the day of the later renewals.
    """
    if anchor >= today:
        return anchor

    if billing_cycle == "weekly":
        days_since_last_renewal = (today - anchor).days % DAYS_PER_WEEK
        if days_since_last_renewal == 0:
            return today
        return today + timedelta(days=DAYS_PER_WEEK - days_since_last_renewal)

    cycle = MONTHS_PER_CYCLE[billing_cycle]
    months = (today.year - anchor.year) * 12 + today.month - anchor.month
    # Go back to the last month with a renewal. It can be the current month.
    months -= months % cycle
    renewal = add_months(anchor, months)
    if renewal < today:
        renewal = add_months(anchor, months + cycle)
    return renewal


def add_months(anchor: date, months: int) -> date:
    """Use the day of the anchor, or the last day of a shorter month."""
    years, month_index = divmod(anchor.month - 1 + months, 12)
    year, month = anchor.year + years, month_index + 1
    last_day = monthrange(year, month)[1]
    return date(year, month, min(anchor.day, last_day))
