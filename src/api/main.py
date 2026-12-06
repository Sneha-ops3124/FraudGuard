from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.responses import FileResponse
import joblib
import pandas as pd
from pydantic import BaseModel, Field

from src.api.auth.routes import router as auth_router
from src.api.routes.monitoring import router as monitoring_router
from src.api.routes.rules import router as rules_router
from src.api.routes.transactions import router as transactions_router
from src.features import build_features

ARTIFACT_PATH = Path("models/v1/fraud_artifact.joblib")
artifact: dict[str, Any] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global artifact
    if ARTIFACT_PATH.exists():
        artifact = joblib.load(ARTIFACT_PATH)
    yield


app = FastAPI(title="Fraud Detection API", version="0.1.0", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(transactions_router)
app.include_router(rules_router)
app.include_router(monitoring_router)


class TransactionRequest(BaseModel):
    transaction_id: str
    user_id: str
    card_id: str
    merchant_id: str
    mcc: str
    country: str
    home_country: str | None = None
    device_id: str
    amount: float = Field(..., gt=0)
    timestamp: str
    lat: float | None = None
    lon: float | None = None


class PredictionResponse(BaseModel):
    transaction_id: str
    fraud_score: float
    decision: str
    triggered_rules: list[str]
    reasons: list[str]


def extract_reasons(row: pd.Series) -> list[str]:
    reasons: list[str] = []
    if row.get("impossible_travel", 0) == 1:
        reasons.append("Impossible travel speed between recent transactions")
    if row.get("small_attempts_10m", 0) >= 3:
        reasons.append(f"{int(row['small_attempts_10m'])} small card attempts in last 10 minutes")
    if row.get("card_txns_1h", 0) >= 5:
        reasons.append(f"High card velocity ({int(row['card_txns_1h'])} txns in last 1 hour)")
    if row.get("amount_to_user_mean", 0) >= 5.0:
        reasons.append(f"Amount is {row['amount_to_user_mean']:.1f}x user average")
    if row.get("is_new_country", 0) == 1:
        reasons.append("Transaction from a new country for this user")
    if row.get("is_new_device", 0) == 1:
        reasons.append("Transaction from an unseen device")
    return reasons[:4]


@app.get("/")
def dashboard() -> FileResponse:
    return FileResponse("src/frontend/index.html")


@app.post("/predict", response_model=PredictionResponse)
def predict_transaction(txn: TransactionRequest) -> PredictionResponse:
    df = pd.DataFrame([txn.model_dump()])
    feat_df = build_features(df)
    latest = feat_df.iloc[-1]

    if artifact:
        model = artifact["model_pipeline"]
        threshold = float(artifact.get("threshold", 0.5))
        score = float(model.predict_proba(feat_df[artifact["features"]])[:, 1][-1])
    else:
        threshold = 0.5
        score = min(0.99, 0.1 * len(extract_reasons(latest)))

    triggered_rules: list[str] = []
    if latest.get("impossible_travel", 0) == 1 and txn.amount > 1000:
        triggered_rules.append("RULE_IMPOSSIBLE_TRAVEL_HIGH_AMT")

    if "RULE_IMPOSSIBLE_TRAVEL_HIGH_AMT" in triggered_rules or score >= 0.90:
        decision = "BLOCK"
    elif score >= max(0.50, threshold):
        decision = "REVIEW"
    else:
        decision = "APPROVE"

    return PredictionResponse(
        transaction_id=txn.transaction_id,
        fraud_score=round(score, 4),
        decision=decision,
        triggered_rules=triggered_rules,
        reasons=extract_reasons(latest),
    )
