from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path
import numpy as np
import pandas as pd


def generate_transactions(n_rows: int = 5000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start_ts = datetime(2026, 10, 1, 0, 0, tzinfo=timezone.utc)

    users = [f"user_{i:04d}" for i in range(1, 251)]
    cards = [f"card_{i:04d}" for i in range(1, 301)]
    merchants = [f"merch_{i:03d}" for i in range(1, 81)]
    mccs = ["5411", "5812", "5999", "4814", "5732", "7995"]
    countries = ["IN", "US", "GB", "SG", "AE"]
    coords = {
        "IN": (22.5726, 88.3639),
        "US": (40.7128, -74.0060),
        "GB": (51.5074, -0.1278),
        "SG": (1.3521, 103.8198),
        "AE": (25.2048, 55.2708),
    }

    user_home = {u: countries[i % len(countries)] for i, u in enumerate(users)}
    user_card = {u: cards[i % len(cards)] for i, u in enumerate(users)}
    user_device = {u: f"dev_{i:04d}" for i, u in enumerate(users)}

    rows = []
    curr_time = start_ts
    for idx in range(n_rows):
        curr_time = curr_time + timedelta(minutes=int(rng.integers(1, 15)))
        u = str(rng.choice(users))
        home_c = user_home[u]

        is_fraud = int(rng.random() < 0.015)
        if is_fraud == 0:
            amount = float(np.round(rng.lognormal(mean=6.2, sigma=0.7), 2))
            country = home_c if rng.random() < 0.95 else str(rng.choice(countries))
            device_id = user_device[u] if rng.random() < 0.95 else f"dev_{int(rng.integers(9000, 9100))}"
            merchant_id = str(rng.choice(merchants))
            mcc = str(rng.choice(mccs))
        else:
            if rng.random() < 0.35:
                amount = float(np.round(rng.uniform(10.0, 80.0), 2))
            else:
                amount = float(np.round(rng.uniform(15000.0, 95000.0), 2))
            other_countries = [c for c in countries if c != home_c]
            country = str(rng.choice(other_countries)) if rng.random() < 0.7 else home_c
            device_id = f"dev_{int(rng.integers(9000, 9100))}" if rng.random() < 0.75 else user_device[u]
            merchant_id = str(rng.choice(merchants))
            mcc = str(rng.choice(["5999", "7995", "5732", "5411"]))

        c_lat, c_lon = coords[country]
        rows.append(
            {
                "transaction_id": f"txn_{idx:06d}",
                "user_id": u,
                "card_id": user_card[u],
                "merchant_id": merchant_id,
                "mcc": mcc,
                "country": country,
                "home_country": home_c,
                "device_id": device_id,
                "amount": amount,
                "timestamp": curr_time.isoformat(),
                "lat": float(c_lat + rng.normal(0, 0.05)),
                "lon": float(c_lon + rng.normal(0, 0.05)),
                "is_fraud": is_fraud,
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    out_file = Path("data/processed/transactions.parquet")
    out_file.parent.mkdir(parents=True, exist_ok=True)
    df = generate_transactions()
    df.to_parquet(out_file, index=False)
    print(f"Saved {len(df)} rows to {out_file}")


if __name__ == "__main__":
    main()
