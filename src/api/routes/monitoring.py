from __future__ import annotations

from fastapi import APIRouter, Depends

from src.api.auth.routes import get_current_user
from src.monitoring.psi import compute_drift_report

router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@router.get("/drift")
def get_drift_metrics(_: dict = Depends(get_current_user)) -> dict:
    return compute_drift_report()
