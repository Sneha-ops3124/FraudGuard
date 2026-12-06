from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_predict_endpoint():
    payload = {
        "transaction_id": "t_api_1",
        "user_id": "u1",
        "card_id": "c1",
        "merchant_id": "m1",
        "mcc": "5411",
        "country": "IN",
        "home_country": "IN",
        "device_id": "d1",
        "amount": 250.0,
        "timestamp": "2026-12-01T12:00:00Z",
        "lat": 22.5726,
        "lon": 88.3639,
    }
    res = client.post("/predict", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert 0.0 <= body["fraud_score"] <= 1.0
    assert body["decision"] in {"APPROVE", "REVIEW", "BLOCK"}
