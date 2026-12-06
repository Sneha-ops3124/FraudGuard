import pandas as pd
from src.features import build_features, haversine_km


def test_haversine_distance_positive():
    dist = haversine_km(22.5726, 88.3639, 51.5074, -0.1278)
    assert dist > 7000.0


def test_impossible_travel_and_velocity():
    df = pd.DataFrame(
        [
            {
                "transaction_id": "t1",
                "user_id": "u1",
                "card_id": "c1",
                "merchant_id": "m1",
                "mcc": "5411",
                "country": "IN",
                "home_country": "IN",
                "device_id": "d1",
                "amount": 50.0,
                "timestamp": "2026-12-01T10:00:00Z",
                "lat": 22.5726,
                "lon": 88.3639,
            },
            {
                "transaction_id": "t2",
                "user_id": "u1",
                "card_id": "c1",
                "merchant_id": "m2",
                "mcc": "5999",
                "country": "GB",
                "home_country": "IN",
                "device_id": "d2",
                "amount": 50000.0,
                "timestamp": "2026-12-01T10:15:00Z",
                "lat": 51.5074,
                "lon": -0.1278,
            },
        ]
    )
    out = build_features(df)
    second_row = out[out["transaction_id"] == "t2"].iloc[0]
    assert second_row["impossible_travel"] == 1
    assert second_row["small_attempts_10m"] == 1.0
    assert second_row["is_new_country"] == 1
