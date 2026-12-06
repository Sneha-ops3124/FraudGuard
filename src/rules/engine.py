from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import secrets
from typing import Any


@dataclass(frozen=True)
class RuleHit:
    rule_id: str
    description: str
    action: str
    priority: int


def evaluate_rules(features: dict[str, Any], amount: float, ml_score: float, threshold: float = 0.5) -> dict[str, Any]:
    hits: list[RuleHit] = []

    impossible_travel = int(features.get("impossible_travel", 0) or 0) == 1
    small_attempts_10m = int(features.get("small_attempts_10m", 0) or 0)
    card_txns_1h = int(features.get("card_txns_1h", 0) or 0)
    amt_ratio = float(features.get("amount_to_user_mean", 0.0) or 0.0)
    is_new_country = int(features.get("is_new_country", 0) or 0) == 1
    is_new_device = int(features.get("is_new_device", 0) or 0) == 1

    if impossible_travel and amount > 1000:
        hits.append(
            RuleHit(
                rule_id="R001",
                description="Impossible travel speed with transaction amount > 1000",
                action="BLOCK",
                priority=10,
            )
        )

    if small_attempts_10m >= 3 or card_txns_1h >= 8:
        hits.append(
            RuleHit(
                rule_id="R002",
                description="Rapid card-testing or high hourly velocity detected",
                action="REVIEW",
                priority=20,
            )
        )

    if is_new_device and is_new_country and amt_ratio >= 5.0:
        hits.append(
            RuleHit(
                rule_id="R003",
                description="Unseen device + new country + high amount relative to user mean",
                action="REVIEW",
                priority=30,
            )
        )

    hits.sort(key=lambda r: r.priority)
    triggered_ids = [h.rule_id for h in hits]

    if any(h.action == "BLOCK" for h in hits) or ml_score >= 0.90:
        decision = "BLOCK"
    elif any(h.action == "REVIEW" for h in hits) or ml_score >= max(0.50, threshold):
        decision = "REVIEW"
    else:
        decision = "APPROVE"

    requires_otp = decision == "REVIEW"

    return {
        "decision": decision,
        "requires_otp": requires_otp,
        "triggered_rules": triggered_ids,
        "rule_details": [h.__dict__ for h in hits],
    }


class OtpManager:
    """In-memory step-up OTP store with SHA-256 hashing, TTL, and attempt limit."""

    def __init__(self, ttl_minutes: int = 5, max_attempts: int = 3) -> None:
        self.ttl_minutes = ttl_minutes
        self.max_attempts = max_attempts
        self._challenges: dict[str, dict[str, Any]] = {}

    @staticmethod
    def _hash_code(code: str) -> str:
        return hashlib.sha256(code.encode("utf-8")).hexdigest()

    def issue_otp(self, transaction_id: str, user_id: str) -> dict[str, Any]:
        code = f"{secrets.randbelow(900000) + 100000:06d}"
        now = datetime.now(timezone.utc)
        expires_at = now + timedelta(minutes=self.ttl_minutes)

        self._challenges[transaction_id] = {
            "transaction_id": transaction_id,
            "user_id": user_id,
            "code_hash": self._hash_code(code),
            "attempts_left": self.max_attempts,
            "expires_at": expires_at,
            "verified": False,
        }

        return {
            "transaction_id": transaction_id,
            "user_id": user_id,
            "otp_code": code,
            "expires_in_seconds": self.ttl_minutes * 60,
            "max_attempts": self.max_attempts,
        }

    def verify_otp(self, transaction_id: str, code: str) -> dict[str, Any]:
        record = self._challenges.get(transaction_id)
        if not record:
            return {"valid": False, "reason": "No active OTP challenge found"}

        now = datetime.now(timezone.utc)
        if now > record["expires_at"]:
            del self._challenges[transaction_id]
            return {"valid": False, "reason": "OTP expired"}

        if record["attempts_left"] <= 0:
            return {"valid": False, "reason": "Maximum OTP attempts exceeded"}

        if self._hash_code(code.strip()) == record["code_hash"]:
            record["verified"] = True
            return {"valid": True, "reason": "OTP verified", "new_status": "APPROVED"}

        record["attempts_left"] -= 1
        return {
            "valid": False,
            "reason": "Invalid OTP code",
            "attempts_left": record["attempts_left"],
        }


otp_manager = OtpManager(ttl_minutes=5, max_attempts=3)
