from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def calculate_psi(expected: pd.Series, actual: pd.Series, buckets: int = 10) -> float:
    exp = pd.to_numeric(expected, errors="coerce").dropna().to_numpy(dtype=float)
    act = pd.to_numeric(actual, errors="coerce").dropna().to_numpy(dtype=float)

    if len(exp) == 0 or len(act) == 0:
        return 0.0

    quantiles = np.linspace(0, 100, buckets + 1)
    cut_points = np.unique(np.percentile(exp, quantiles))
    if len(cut_points) <= 1:
        return 0.0

    exp_counts, _ = np.histogram(exp, bins=cut_points)
    act_counts, _ = np.histogram(act, bins=cut_points)

    exp_pct = np.clip(exp_counts / max(1, len(exp)), 1e-4, None)
    act_pct = np.clip(act_counts / max(1, len(act)), 1e-4, None)

    psi = float(np.sum((act_pct - exp_pct) * np.log(act_pct / exp_pct)))
    return round(max(0.0, psi), 4)


def classify_psi(psi_value: float) -> str:
    if psi_value < 0.10:
        return "STABLE"
    if psi_value <= 0.25:
        return "WATCH"
    return "DRIFT"


def compute_drift_report(data_path: Path = Path("data/processed/transactions.parquet")) -> dict[str, Any]:
    features_to_check = ["amount", "fraud_score"]

    if data_path.exists():
        df = pd.read_parquet(data_path)
        if len(df) >= 20:
            mid = len(df) // 2
            ref_df = df.iloc[:mid]
            cur_df = df.iloc[mid:]
            reports = []
            for col in ["amount"]:
                if col in df.columns:
                    val = calculate_psi(ref_df[col], cur_df[col])
                    reports.append(
                        {
                            "feature": col,
                            "psi": val,
                            "status": classify_psi(val),
                        }
                    )
            if reports:
                return {"source": str(data_path), "features": reports}

    rng = np.random.default_rng(42)
    ref_amt = rng.lognormal(mean=6.0, sigma=0.8, size=500)
    cur_amt = rng.lognormal(mean=6.05, sigma=0.82, size=500)
    cur_vel = rng.poisson(lam=2.4, size=500)
    ref_vel = rng.poisson(lam=2.0, size=500)

    return {
        "source": "synthetic_baseline_fallback",
        "features": [
            {
                "feature": "amount_to_user_mean",
                "psi": calculate_psi(pd.Series(ref_amt), pd.Series(cur_amt)),
                "status": classify_psi(calculate_psi(pd.Series(ref_amt), pd.Series(cur_amt))),
            },
            {
                "feature": "card_txns_1h",
                "psi": calculate_psi(pd.Series(ref_vel), pd.Series(cur_vel)),
                "status": classify_psi(calculate_psi(pd.Series(ref_vel), pd.Series(cur_vel))),
            },
        ],
    }
