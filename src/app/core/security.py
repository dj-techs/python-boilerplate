"""Security helpers: password hashing, token signing, constant-time compares.

Keep this module thin. Crypto is easy to misuse — prefer well-tested
primitives (`bcrypt`, `secrets`, `hmac.compare_digest`) over hand-rolled
algorithms.
"""

from __future__ import annotations

import hmac
import secrets

import bcrypt


def hash_password(plaintext: str) -> str:
    """Hash a password with bcrypt (cost 12). Result is salted automatically."""
    if not plaintext:
        msg = "password must not be empty"
        raise ValueError(msg)
    return bcrypt.hashpw(plaintext.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")


def verify_password(plaintext: str, hashed: str) -> bool:
    """Constant-time password verification."""
    try:
        return bcrypt.checkpw(plaintext.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def generate_token(nbytes: int = 32) -> str:
    """Cryptographically-strong URL-safe token."""
    return secrets.token_urlsafe(nbytes)


def constant_time_equals(a: str, b: str) -> bool:
    """Constant-time string equality. Use for comparing API keys, signatures, etc."""
    return hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))
