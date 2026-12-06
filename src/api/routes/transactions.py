from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
import pandas as pd
from pydantic import BaseModel

from src.api.auth.routes import get_current_user, record_audit, require_roles

router = APIRouter(tags=["transactions"])

DATA_PATH = Path("data/processed/transactions.parquet")
_TRANSACTIONS_STORE: list[dict] = []


def _load_initial_transactions() -> list[dict]:
    if _TRANSACTIONS_STORE:
        return _TRANSACTIONS_STORE
    if not DATA_PATH.exists():
        return []

    df = pd.read_parquet(DATA_PATH).tail(100)
    for _, row in df.iterrows():
        amt = float(row["amount"])
        fraud_flag = int(row.get("is_fraud", 0))
        score = round(0.92 if fraud_flag == 1 and amt > 10000 else (0.68 if fraud_flag == 1 else 0.08), 4)
        decision = "BLOCK" if score >= 0.90 else ("REVIEW" if score >= 0.50 else "APPROVE")
        status = "PENDING_REVIEW" if decision in {"BLOCK", "REVIEW"} else "AUTO_APPROVED"
        _TRANSACTIONS_STORE.append(
            {
                "transaction_id": str(row["transaction_id"]),
                "user_id": str(row["user_id"]),
                "card_id": str(row["card_id"]),
                "merchant_id": str(row["merchant_id"]),
                "mcc": str(row["mcc"]),
                "country": str(row["country"]),
                "amount": amt,
                "timestamp": str(row["timestamp"]),
                "fraud_score": score,
                "decision": decision,
                "status": status,
                "review_note": None,
                "reviewed_by": None,
                "reviewed_at": None,
            }
        )
    return _TRANSACTIONS_STORE


class ReviewRequest(BaseModel):
    outcome: Literal["CONFIRMED_FRAUD", "LEGITIMATE", "APPROVED", "BLOCKED"]
    note: str = ""


@router.get("/transactions")
def list_transactions(
    decision: str | None = Query(default=None),
    status: str | None = Query(default=None),
    min_amount: float | None = Query(default=None),
    _: dict = Depends(get_current_user),
) -> dict:
    items = _load_initial_transactions()
    filtered = items
    if decision:
        filtered = [t for t in filtered if t["decision"].upper() == decision.upper()]
    if status:
        filtered = [t for t in filtered if t["status"].upper() == status.upper()]
    if min_amount is not None:
        filtered = [t for t in filtered if t["amount"] >= min_amount]

    return {"count": len(filtered), "items": filtered}


@router.post("/transactions/{transaction_id}/review")
def review_transaction(
    transaction_id: str,
    body: ReviewRequest,
    user: dict = Depends(require_roles("Admin", "Analyst")),
) -> dict:
    items = _load_initial_transactions()
    for txn in items:
        if txn["transaction_id"] == transaction_id:
            txn["status"] = body.outcome
            txn["review_note"] = body.note
            txn["reviewed_by"] = user["sub"]
            txn["reviewed_at"] = datetime.now(timezone.utc).isoformat()
            record_audit(
                "TRANSACTION_REVIEWED",
                user["sub"],
                f"txn={transaction_id}, outcome={body.outcome}",
            )
            return {"status": "updated", "transaction": txn}

    raise HTTPException(status_code=404, detail="Transaction not found")


@router.get("/metrics")
def get_metrics(_: dict = Depends(get_current_user)) -> dict:
    items = _load_initial_transactions()
    total = len(items)
    blocked = sum(1 for t in items if t["decision"] == "BLOCK")
    reviewed_queue = sum(1 for t in items if t["decision"] == "REVIEW")
    approved = sum(1 for t in items if t["decision"] == "APPROVE")
    completed_reviews = sum(1 for t in items if t["reviewed_by"] is not None)
    at_risk_amount = round(sum(t["amount"] for t in items if t["decision"] in {"BLOCK", "REVIEW"}), 2)
    prevented_amount = round(
        sum(t["amount"] for t in items if t["status"] in {"CONFIRMED_FRAUD", "BLOCKED"}), 2
    )

    return {
        "total_transactions": total,
        "decisions": {
            "BLOCK": blocked,
            "REVIEW": reviewed_queue,
            "APPROVE": approved,
        },
        "completed_reviews": completed_reviews,
        "at_risk_amount": at_risk_amount,
        "prevented_amount": prevented_amount,
    }
