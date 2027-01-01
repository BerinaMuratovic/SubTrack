"""Defines and checks the data that the API receives and returns."""

import re
import unicodedata
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    StringConstraints,
)

MAX_EMAIL_LENGTH = 254
MIN_PASSWORD_LENGTH = 15
MAX_PASSWORD_LENGTH = 128
MAX_CATEGORY_NAME_LENGTH = 50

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
