"""Single-author minimal authentication using .env credentials and HttpOnly signed cookies."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import time
from fastapi import HTTPException, Request, Response, status

from . import config

PBKDF2_ITERATIONS = 260_000


def hash_password(password: str, salt: str | None = None) -> str:
    """Create a PBKDF2-SHA256 password hash suitable for ADMIN_PASSWORD_HASH in .env."""
    salt_val = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_val.encode("utf-8"),
        PBKDF2_ITERATIONS,
    ).hex()
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt_val}${digest}"


def verify_password(password: str) -> bool:
    """Verify password against ADMIN_PASSWORD_HASH (preferred) or ADMIN_PASSWORD fallback."""
    configured_hash = config.ADMIN_PASSWORD_HASH
    if configured_hash:
        parts = configured_hash.split("$")
        if len(parts) == 4 and parts[0] == "pbkdf2_sha256":
            try:
                iterations = int(parts[1])
            except ValueError:
                return False
            salt_val, expected_hex = parts[2], parts[3]
            computed = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt_val.encode("utf-8"),
                iterations,
            ).hex()
            return hmac.compare_digest(computed, expected_hex)
        return False

    return hmac.compare_digest(password, config.ADMIN_PASSWORD)


def _sign(payload: str) -> str:
    return hmac.new(
        config.SESSION_SECRET.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def create_session_token(max_age_seconds: int | None = None) -> str:
    ttl = max_age_seconds if max_age_seconds is not None else config.SESSION_MAX_AGE_SECONDS
    expires_at = int(time.time()) + ttl
    payload = f"admin:{expires_at}"
    sig = _sign(payload)
    return f"{payload}:{sig}"


def verify_session_token(token: str | None) -> bool:
    if not token:
        return False
    parts = token.split(":")
    if len(parts) != 3:
        return False
    role, expires_str, provided_sig = parts
    if role != "admin":
        return False
    try:
        expires_at = int(expires_str)
    except ValueError:
        return False
    if expires_at < int(time.time()):
        return False
    expected_sig = _sign(f"{role}:{expires_str}")
    return hmac.compare_digest(provided_sig, expected_sig)


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=config.SESSION_COOKIE_NAME,
        value=token,
        max_age=config.SESSION_MAX_AGE_SECONDS,
        httponly=True,
        samesite="lax",
        secure=config.COOKIE_SECURE,
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        key=config.SESSION_COOKIE_NAME,
        httponly=True,
        samesite="lax",
        secure=config.COOKIE_SECURE,
        path="/",
    )


def is_authenticated(request: Request) -> bool:
    token = request.cookies.get(config.SESSION_COOKIE_NAME)
    return verify_session_token(token)


def require_admin(request: Request) -> bool:
    """FastAPI dependency that guards all write endpoints."""
    if not is_authenticated(request):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin authentication required.",
        )
    return True
