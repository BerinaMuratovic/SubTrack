"""Tests for hashing and checking passwords (V4). They do not need PostgreSQL."""

from unittest.mock import MagicMock

import pytest

from app.services import passwords
from app.services.passwords import hash_password, is_password_correct

# The spaces at both ends belong to the password.
PASSWORD = "  a long test phrase  "
VALID_HASH = hash_password(PASSWORD)


def test_hash_uses_the_approved_settings() -> None:
    assert VALID_HASH.startswith("$argon2id$v=19$m=19456,t=2,p=1$")
    assert PASSWORD.strip() not in VALID_HASH


def test_same_password_gets_a_different_hash_each_time() -> None:
    assert hash_password(PASSWORD) != VALID_HASH


def test_correct_password_is_accepted() -> None:
    assert is_password_correct(PASSWORD, VALID_HASH) is True


@pytest.mark.parametrize(
    "password",
    [PASSWORD.strip(), PASSWORD.upper(), PASSWORD[:-1]],
    ids=["without-spaces", "capitals", "shortened"],
)
def test_similar_password_is_rejected(password: str) -> None:
    assert is_password_correct(password, VALID_HASH) is False


def test_all_128_characters_count() -> None:
    stored_hash = hash_password("a" * 128)

    assert is_password_correct("a" * 128, stored_hash) is True
    assert is_password_correct("a" * 127 + "b", stored_hash) is False


@pytest.mark.parametrize(
    "stored_hash",
    [
        None,
        "!seed-user-cannot-log-in",
        "x",
        VALID_HASH[:-10],
        VALID_HASH.replace("m=19456", "m=abc"),
        VALID_HASH[:-1] + "é",
    ],
    ids=["missing", "sample-user", "text", "cut-off", "damaged-settings", "non-ascii"],
)
def test_unusable_hash_is_rejected_after_a_hash_calculation(
    stored_hash: str | None, monkeypatch: pytest.MonkeyPatch
) -> None:
    hasher = MagicMock(wraps=passwords._hasher)
    monkeypatch.setattr(passwords, "_hasher", hasher)

    assert is_password_correct(PASSWORD, stored_hash) is False

    # The last check used the valid dummy hash, so it took the usual time.
    hasher.verify.assert_called_with(passwords._DUMMY_HASH, PASSWORD)
