from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Literal
from fastapi import APIRouter, Depends, Header, HTTPException
import jwt
from pydantic import BaseModel

from src.api.auth.security import (
    create_token,
    decode_token,
    hash_password,
    is_token_revoked,
    revoke_token_jti,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])

USERS_DB: dict[str, dict] = {
    "admin@fraudguard.local": {
        "email": "admin@fraudguard.local",
        "password_hash": hash_password("Admin@12345"),
        "role": "Admin",
        "failed_attempts": 0,
        "lock_until": None,
    },
    "analyst@fraudguard.local": {
        "email": "analyst@fraudguard.local",
        "password_hash": hash_password("Analyst@12345"),
        "role": "Analyst",
        "failed_attempts": 0,
        "lock_until": None,
    },
    "viewer@fraudguard.local": {
        "email": "viewer@fraudguard.local",
        "password_hash": hash_password("Viewer@12345"),
        "role": "Viewer",
        "failed_attempts": 0,
        "lock_until": None,
    },
}

AUDIT_LOG: list[dict] = []


class RegisterRequest(BaseModel):
    email: str
    password: str
    role: Literal["Admin", "Analyst", "Viewer"] = "Viewer"


class LoginRequest(BaseModel):
    email: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


def record_audit(event: str, actor: str, detail: str) -> None:
    AUDIT_LOG.append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "event": event,
            "actor": actor,
            "detail": detail,
        }
    )


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid bearer token")
    token = authorization.split(" ", 1)[1].strip()
    try:
        payload = decode_token(token)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Expected access token")
    if is_token_revoked(payload["jti"]):
        raise HTTPException(status_code=401, detail="Token revoked")

    return payload


def require_roles(*allowed_roles: str):
    def checker(user: dict = Depends(get_current_user)) -> dict:
        if user.get("role") not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user

    return checker


@router.post("/register", status_code=201)
def register(body: RegisterRequest) -> dict:
    email = body.email.strip().lower()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if len(body.password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    if email in USERS_DB:
        raise HTTPException(status_code=409, detail="Account already exists with this email")

    role = body.role
    USERS_DB[email] = {
        "email": email,
        "password_hash": hash_password(body.password),
        "role": role,
        "failed_attempts": 0,
        "lock_until": None,
    }
    record_audit("USER_REGISTERED", email, f"Assigned role={role}")

    access_token, _, expires_in = create_token(email, role, "access")
    refresh_token, _, _ = create_token(email, role, "refresh")
    return {
        "message": "Account created successfully",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": expires_in,
        "role": role,
    }


@router.post("/login")
def login(body: LoginRequest) -> dict:
    email = body.email.strip().lower()
    user = USERS_DB.get(email)
    now = datetime.now(timezone.utc)

    if not user:
        record_audit("LOGIN_FAILED", email, "Unknown user")
        raise HTTPException(status_code=401, detail="Invalid credentials")

    lock_until = user.get("lock_until")
    if lock_until and now < lock_until:
        record_audit("LOGIN_LOCKED", email, "Account locked")
        raise HTTPException(status_code=423, detail="Account locked due to failed logins")

    if not verify_password(body.password, user["password_hash"]):
        user["failed_attempts"] += 1
        if user["failed_attempts"] >= 5:
            user["lock_until"] = now + timedelta(minutes=15)
            user["failed_attempts"] = 0
            record_audit("ACCOUNT_LOCKED", email, "5 failed login attempts")
        else:
            record_audit("LOGIN_FAILED", email, f"Attempt {user['failed_attempts']}/5")
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user["failed_attempts"] = 0
    user["lock_until"] = None

    access_token, _, expires_in = create_token(email, user["role"], "access")
    refresh_token, _, _ = create_token(email, user["role"], "refresh")
    record_audit("LOGIN_SUCCESS", email, f"Role={user['role']}")

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": expires_in,
        "role": user["role"],
    }


@router.post("/refresh")
def refresh_tokens(body: RefreshRequest) -> dict:
    try:
        payload = decode_token(body.refresh_token)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    if payload.get("type") != "refresh" or is_token_revoked(payload["jti"]):
        raise HTTPException(status_code=401, detail="Refresh token invalid or revoked")

    remaining_ttl = max(1, int(payload["exp"] - datetime.now(timezone.utc).timestamp()))
    revoke_token_jti(payload["jti"], remaining_ttl)

    new_access, _, expires_in = create_token(payload["sub"], payload["role"], "access")
    new_refresh, _, _ = create_token(payload["sub"], payload["role"], "refresh")
    return {
        "access_token": new_access,
        "refresh_token": new_refresh,
        "token_type": "bearer",
        "expires_in": expires_in,
    }


@router.post("/logout")
def logout(user: dict = Depends(get_current_user)) -> dict:
    remaining_ttl = max(1, int(user["exp"] - datetime.now(timezone.utc).timestamp()))
    revoke_token_jti(user["jti"], remaining_ttl)
    record_audit("LOGOUT", user["sub"], "Access token revoked")
    return {"status": "logged_out"}


@router.get("/me")
def me(user: dict = Depends(get_current_user)) -> dict:
    return {"email": user["sub"], "role": user["role"]}


@router.get("/audit-logs")
def get_audit_logs(_: dict = Depends(require_roles("Admin"))) -> dict:
    return {"items": AUDIT_LOG}
