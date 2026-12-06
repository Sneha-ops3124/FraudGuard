from __future__ import annotations

from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_curve
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
import xgboost as xgb

from src.features import build_features

NUMERIC_FEATURES = [
    "log_amount",
    "amount_to_user_mean",
    "amount_user_zscore",
    "hour_of_day",
    "day_of_week",
    "is_night",
    "seconds_since_last_user_txn",
    "card_txns_1h",
    "card_txns_24h",
    "card_txns_7d",
    "small_attempts_10m",
    "is_new_merchant",
    "is_new_device",
    "is_new_country",
    "impossible_travel",
    "country_differs_from_home",
    "mcc_avg_amount",
    "mcc_max_amount",
]

CATEGORICAL_FEATURES = ["mcc", "country"]


def time_split(
    df: pd.DataFrame,
    train_frac: float = 0.70,
    val_frac: float = 0.15,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ordered = df.sort_values(["timestamp", "transaction_id"]).reset_index(drop=True)
    n = len(ordered)
    train_end = int(n * train_frac)
    val_end = int(n * (train_frac + val_frac))
    return ordered.iloc[:train_end], ordered.iloc[train_end:val_end], ordered.iloc[val_end:]


def choose_best_threshold(
    y_true: np.ndarray,
    y_scores: np.ndarray,
    cost_per_miss: float = 500.0,
    cost_per_false_alarm: float = 15.0,
) -> tuple[float, float]:
    precision, recall, thresholds = precision_recall_curve(y_true, y_scores)
    best_thresh = 0.5
    best_cost = float("inf")
    total_pos = np.sum(y_true == 1)
    total_neg = np.sum(y_true == 0)

    for p, r, t in zip(precision[:-1], recall[:-1], thresholds):
        tp = r * total_pos
        fn = total_pos - tp
        fp = (tp / p - tp) if p > 0 else total_neg
        total_cost = (fn * cost_per_miss) + (fp * cost_per_false_alarm)
        if total_cost < best_cost:
            best_cost = float(total_cost)
            best_thresh = float(t)

    return best_thresh, best_cost


def build_preprocessor() -> ColumnTransformer:
    num_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    cat_pipe = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("ohe", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", num_pipe, NUMERIC_FEATURES),
            ("cat", cat_pipe, CATEGORICAL_FEATURES),
        ]
    )


def main(data_path: str = "data/processed/transactions.parquet", out_dir: str = "models/v1") -> None:
    raw_df = pd.read_parquet(data_path)
    feat_df = build_features(raw_df)
    train_df, val_df, test_df = time_split(feat_df)

    feature_cols = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    X_train, y_train = train_df[feature_cols], train_df["is_fraud"].astype(int)
    X_val, y_val = val_df[feature_cols], val_df["is_fraud"].astype(int)
    X_test, y_test = test_df[feature_cols], test_df["is_fraud"].astype(int)

    baseline_pipe = Pipeline(
        steps=[
            ("prep", build_preprocessor()),
            ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )
    baseline_pipe.fit(X_train, y_train)
    val_base_scores = baseline_pipe.predict_proba(X_val)[:, 1]
    val_base_pr_auc = average_precision_score(y_val, val_base_scores)
    print(f"Baseline (LogReg) Val PR-AUC: {val_base_pr_auc:.4f}")

    neg_count = max(1, int((y_train == 0).sum()))
    pos_count = max(1, int((y_train == 1).sum()))
    xgb_pipe = Pipeline(
        steps=[
            ("prep", build_preprocessor()),
            (
                "clf",
                xgb.XGBClassifier(
                    n_estimators=300,
                    max_depth=5,
                    learning_rate=0.05,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    scale_pos_weight=neg_count / pos_count,
                    eval_metric="aucpr",
                    random_state=42,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    xgb_pipe.fit(X_train, y_train)
    val_xgb_scores = xgb_pipe.predict_proba(X_val)[:, 1]
    val_xgb_pr_auc = average_precision_score(y_val, val_xgb_scores)
    print(f"XGBoost Val PR-AUC: {val_xgb_pr_auc:.4f}")

    best_model = xgb_pipe if val_xgb_pr_auc >= val_base_pr_auc else baseline_pipe
    val_scores = val_xgb_scores if best_model is xgb_pipe else val_base_scores

    threshold, expected_cost = choose_best_threshold(y_val.to_numpy(), val_scores)
    test_scores = best_model.predict_proba(X_test)[:, 1]
    test_preds = (test_scores >= threshold).astype(int)
    test_pr_auc = average_precision_score(y_test, test_scores)

    print(f"Threshold: {threshold:.4f} | Val Cost: {expected_cost:.2f} | Test PR-AUC: {test_pr_auc:.4f}")
    print("Test Confusion Matrix:\n", confusion_matrix(y_test, test_preds))

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "model_pipeline": best_model,
            "threshold": threshold,
            "features": feature_cols,
            "test_pr_auc": float(test_pr_auc),
        },
        out_path / "fraud_artifact.joblib",
    )
    print(f"Saved model artifact -> {out_path / 'fraud_artifact.joblib'}")


if __name__ == "__main__":
    main()
