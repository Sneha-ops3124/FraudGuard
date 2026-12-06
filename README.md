# Fraud Detection with Machine Learning

Problem Statement
Fraud Type: Card-not-present (CNP) fraud.
`Actions`:
`BLOCK`: High risk (`fraud_score >= 0.90` or high-severity block rule triggered).
`REVIEW`: Medium risk (`0.50 <= fraud_score < 0.90` or review rule triggered) — goes to analyst review / step-up verification.
`APPROVE`: Low risk (`fraud_score < 0.50` and no block/review rules triggered).
Target Metrics: Catch at least `80%` of fraud while keeping false positives under `1%` of legitimate transactions, evaluated primarily using **PR-AUC** and cost-minimized thresholding.

How to Run (PowerShell)
.\.venv\Scripts\Activate.ps1
python -m src.generate_data
python -m src.train
uvicorn src.api.main:app --reload
pytest -v
