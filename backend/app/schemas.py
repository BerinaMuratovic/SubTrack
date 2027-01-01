"""Defines and checks the data that the API receives and returns."""

import re
import unicodedata
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Any, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
    WithJsonSchema,
)

MAX_EMAIL_LENGTH = 254
MIN_PASSWORD_LENGTH = 15
MAX_PASSWORD_LENGTH = 128
MAX_CATEGORY_NAME_LENGTH = 50
MAX_SERVICE_NAME_LENGTH = 100
MAX_NOTES_LENGTH = 2000
FIRST_RENEWAL_DATE = date(2000, 1, 1)
LAST_RENEWAL_DATE = date(2100, 12, 31)

# The largest number that fits into an ID column.
MAX_ID = 2**63 - 1

# Visible ASCII characters without @. PostgreSQL checks the same basic structure.
_PART = "[!-?A-~]+"
_EMAIL_FORMAT = re.compile(rf"{_PART}@{_PART}\.{_PART}")


def _prepare_email(email: str) -> str:
    """Remove spaces at both ends, check the email and return it in lowercase."""
    email = email.strip()
    if len(email) > MAX_EMAIL_LENGTH or not _EMAIL_FORMAT.fullmatch(email):
        raise ValueError("The email address is not valid.")
    return email.lower()


def _check_characters(password: SecretStr) -> SecretStr:
    """Refuse incomplete Unicode characters, because they cannot be hashed."""
    try:
        password.get_secret_value().encode()
    except UnicodeEncodeError:
        raise ValueError("The password contains an invalid character.") from None
    return password


Email = Annotated[str, AfterValidator(_prepare_email)]
# SecretStr hides the password when the object is printed.
Password = Annotated[SecretStr, AfterValidator(_check_characters)]


class RegistrationInput(BaseModel):
    email: Email
    password: Password = Field(
        min_length=MIN_PASSWORD_LENGTH, max_length=MAX_PASSWORD_LENGTH
    )


class LoginInput(BaseModel):
    """Has no minimum length, so that a short password is simply a wrong one."""

    email: Email
    password: Password = Field(max_length=MAX_PASSWORD_LENGTH)


class AccountResponse(BaseModel):
    """The only account data that the API returns."""

    id: int
    email: str


# Control characters, line separators and paragraph separators.
_FORBIDDEN_IN_NAMES = {"Cc", "Zl", "Zp"}


def _check_name(name: str) -> str:
    """Refuse characters that cannot be seen in a single line of text."""
    if any(unicodedata.category(letter) in _FORBIDDEN_IN_NAMES for letter in name):
        raise ValueError("The name contains a character that is not allowed.")
    return name


# The spaces at both ends are removed before the length is checked.
CategoryName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=MAX_CATEGORY_NAME_LENGTH
    ),
    AfterValidator(_check_name),
]


class StrictInput(BaseModel):
    """Refuses unknown fields, such as user_id, instead of ignoring them."""

    model_config = ConfigDict(extra="forbid")


class CategoryInput(StrictInput):
    name: CategoryName


class CategoryChanges(StrictInput):
    """Every field can be missing. The default value is never used or saved."""

    name: CategoryName = Field(default=None)


class CategoryResponse(BaseModel):
    id: int
    name: str


# At most eight digits, and at most two decimals.
_PRICE_FORMAT = re.compile(r"[0-9]{1,8}(\.[0-9]{1,2})?")
_DATE_FORMAT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _read_price(price: Any) -> Decimal:
    """Accept only text, because a JSON number may already have been rounded."""
    if not isinstance(price, str) or not _PRICE_FORMAT.fullmatch(price):
        raise ValueError('The price must be text such as "12.99".')
    return Decimal(price).quantize(Decimal("0.01"))


def _check_date_format(value: Any) -> Any:
    """Refuse other notations, such as a number of seconds."""
    if value is not None and not (
        isinstance(value, str) and _DATE_FORMAT.fullmatch(value)
    ):
        raise ValueError("The date must have the form YYYY-MM-DD.")
    return value


def _prepare_notes(notes: str) -> str | None:
    """Allow line breaks and tabs, and treat blank notes as missing."""
    for letter in notes:
        if unicodedata.category(letter) == "Cc" and letter not in "\n\r\t":
            raise ValueError("The notes contain a character that is not allowed.")
    return notes if notes.strip() else None


ServiceName = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True, min_length=1, max_length=MAX_SERVICE_NAME_LENGTH
    ),
    AfterValidator(_check_name),
]
CategoryId = Annotated[int, Field(strict=True, ge=1, le=MAX_ID)]
Price = Annotated[
    Decimal,
    BeforeValidator(_read_price),
    WithJsonSchema({"type": "string", "examples": ["12.99"]}),
]
Currency = Literal[
    "EUR", "USD", "GBP", "CHF", "BAM", "RSD", "SEK",
    "NOK", "DKK", "PLN", "CZK", "HUF", "CAD", "AUD",
]  # fmt: skip
BillingCycle = Literal["weekly", "monthly", "quarterly", "yearly"]
Status = Literal["active", "paused", "cancelled"]
RenewalDate = Annotated[
    date,
    BeforeValidator(_check_date_format),
    Field(ge=FIRST_RENEWAL_DATE, le=LAST_RENEWAL_DATE),
]
Notes = Annotated[
    str, StringConstraints(max_length=MAX_NOTES_LENGTH), AfterValidator(_prepare_notes)
]


class SubscriptionInput(StrictInput):
    """The service checks that an active subscription has a renewal date."""

    service_name: ServiceName
    category_id: CategoryId | None = None
    price: Price
    currency: Currency
    billing_cycle: BillingCycle
    renewal_date: RenewalDate | None = None
    status: Status = "active"
    notes: Notes | None = None


class SubscriptionChanges(StrictInput):
    """Every field can be missing. The default values are never used or saved.

    Only the fields with "| None" can be emptied with null.
    """

    service_name: ServiceName = Field(default=None)
    category_id: CategoryId | None = None
    price: Price = Field(default=None)
    currency: Currency = Field(default=None)
    billing_cycle: BillingCycle = Field(default=None)
    renewal_date: RenewalDate | None = None
    status: Status = Field(default=None)
    notes: Notes | None = None


# An amount is text in the answer, like a price.
Amount = Annotated[Decimal, WithJsonSchema({"type": "string"})]


class SubscriptionResponse(BaseModel):
    id: int
    service_name: str
    category_id: int | None
    price: Annotated[Decimal, WithJsonSchema({"type": "string"})]
    # Calculated from the price, also for paused and cancelled subscriptions.
    monthly_cost: Amount
    yearly_cost: Amount
    currency: str
    billing_cycle: str
    # The date that the user entered.
    renewal_date: date | None
    # The calculated date. It is missing unless the subscription is active.
    next_renewal_date: date | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime


class TotalResponse(BaseModel):
    currency: str
    monthly: Amount
    yearly: Amount


class CategoryTotalResponse(BaseModel):
    # Both are null for subscriptions without a category.
    category_id: int | None
    category_name: str | None
    currency: str
    monthly: Amount
    yearly: Amount


class SpendingResponse(BaseModel):
    active_subscriptions: int
    totals: list[TotalResponse]
    categories: list[CategoryTotalResponse]
