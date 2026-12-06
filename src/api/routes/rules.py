from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from src.api.auth.routes import get_current_user, record_audit
from src.rules.engine import evaluate_rules, otp_manager

router = APIRouter(tags=["rules-and-otp"])


class RuleEvalRequest(BaseModel):
    amount: float
    ml_score: float = 0.0
    threshold: float = 0.5
    features: dict[str, Any] = {}


class OtpRequestBody(BaseModel):
    transaction_id: str
    user_id: str


class OtpVerifyBody(BaseModel):
    transaction_id: str
    code: str


@router.post("/rules/evaluate")
def evaluate_transaction_rules(
    body: RuleEvalRequest,
    _: dict = Depends(get_current_user),
) -> dict:
    return evaluate_rules(
        features=body.features,
        amount=body.amount,
        ml_score=body.ml_score,
        threshold=body.threshold,
    )


@router.post("/otp/request")
def request_step_up_otp(
    body: OtpRequestBody,
    user: dict = Depends(get_current_user),
) -> dict:
    issued = otp_manager.issue_otp(body.transaction_id, body.user_id)
    record_audit("OTP_ISSUED", user["sub"], f"txn={body.transaction_id}, user={body.user_id}")
    return issued


@router.post("/otp/verify")
def verify_step_up_otp(
    body: OtpVerifyBody,
    user: dict = Depends(get_current_user),
) -> dict:
    result = otp_manager.verify_otp(body.transaction_id, body.code)
    event = "OTP_VERIFIED" if result.get("valid") else "OTP_FAILED"
    record_audit(event, user["sub"], f"txn={body.transaction_id}, reason={result.get('reason')}")
    if not result.get("valid") and result.get("reason") == "No active OTP challenge found":
        raise HTTPException(status_code=404, detail=result["reason"])
    return result
