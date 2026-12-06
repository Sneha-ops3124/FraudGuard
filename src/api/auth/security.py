from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import os
import secrets
from typing import Any
import uuid

import jwt

JWT_SECRET = (
    os.getenv("JWT_SECRET_KEY")
    or os.getenv("JWT_SECRET")
    or "fraudguard-dev-secret-key-change-in-production-32b"
)
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = 15
REFRESH_TOKEN_DAYS = 7

_memory_denylist: set[str] = set()


def get_redis_client():
    redis_url = os.getenv("REDIS_URL")
    if not redis_url:
        return None
    try:
        import redis

        return redis.Redis.from_url(redis_url, decode_responses=True)
    except Exception:
        return None


def hash_password(password: str, salt: str | None = None) -> str:
    actual_salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), actual_salt.encode("utf-8"), 120_000
    ).hex()
    return f"{actual_salt}${digest}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt, expected_digest = stored_hash.split("$", 1)
    except ValueError:
        return False
    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000
    ).hex()
    return secrets.compare_digest(actual_digest, expected_digest)


def create_token(subject: str, role: str, token_type: str = "access") -> tuple[str, str, int]:
    now = datetime.now(timezone.utc)
    ttl_seconds = REFRESH_TOKEN_DAYS * 86400 if token_type == "refresh" else ACCESS_TOKEN_MINUTES * 60
    jti = str(uuid.uuid4())
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "type": token_type,
        "jti": jti,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=ttl_seconds)).timestamp()),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return token, jti, ttl_seconds


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])


def revoke_token_jti(jti: str, ttl_seconds: int) -> None:
    client = get_redis_client()
    if client is not None:
        try:
            client.setex(f"revoked:{jti}", max(1, int(ttl_seconds)), "1")
            return
        except Exception:
            pass
    _memory_denylist.add(jti)


def is_token_revoked(jti: str) -> bool:
    client = get_redis_client()
    if client is not None:
        try:
            return bool(client.exists(f"revoked:{jti}"))
        except Exception:
            pass
    return jti in _memory_denylist
