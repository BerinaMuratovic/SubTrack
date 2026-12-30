"""Hashes and checks passwords with Argon2id."""

import secrets

from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, VerifyMismatchError

# A minimum recommended by OWASP: 19 MiB of memory, 2 rounds and 1 thread.
_hasher = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1)

# Checked when there is no usable hash, so that the answer takes a similar time.
_DUMMY_HASH = _hasher.hash(secrets.token_urlsafe())


def hash_password(password: str) -> str:
    """Return the hash to store. The password is used exactly as entered."""
    return _hasher.hash(password)


def is_password_correct(password: str, stored_hash: str | None) -> bool:
    """Check a password. A missing or invalid hash counts as a wrong password."""
    if stored_hash is not None:
        try:
            return _hasher.verify(stored_hash, password)
        except VerifyMismatchError:
            return False
        except (VerificationError, ValueError):
            pass  # The stored hash is invalid. Continue as if there were none.
    try:
        _hasher.verify(_DUMMY_HASH, password)
    except VerifyMismatchError:
        pass
    return False
