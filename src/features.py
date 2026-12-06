from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class FeatureConfig:
    small_amount_threshold: float = 100.0
    card_testing_window_minutes: int = 10
    max_travel_speed_kmh: float = 900.0


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius_km = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    return 2.0 * radius_km * math.asin(min(1.0, math.sqrt(a)))


def compute_impossible_travel_flag(
    prev_ts: pd.Timestamp | None,
    curr_ts: pd.Timestamp,
    prev_lat: float | None,
    prev_lon: float | None,
    curr_lat: float | None,
    curr_lon: float | None,
    max_kmh: float = 900.0,
) -> int:
    if (
        prev_ts is None
        or pd.isna(prev_ts)
        or any(v is None or pd.isna(v) for v in (prev_lat, prev_lon, curr_lat, curr_lon))
    ):
        return 0

    elapsed_hours = (curr_ts - prev_ts).total_seconds() / 3600.0
    distance_km = haversine_km(float(prev_lat), float(prev_lon), float(curr_lat), float(curr_lon))

    if elapsed_hours <= 0:
        return 1 if distance_km > 0.1 else 0

    return int((distance_km / elapsed_hours) > max_kmh)


def build_features(
    df: pd.DataFrame,
    config: FeatureConfig = FeatureConfig(),
) -> pd.DataFrame:
    data = df.copy()
    data["timestamp"] = pd.to_datetime(data["timestamp"], utc=True)
    data["amount"] = data["amount"].astype(float)
    data = data.sort_values(["timestamp", "transaction_id"]).reset_index(drop=True)

    data["log_amount"] = np.log1p(np.maximum(data["amount"], 0.0))

    user_grp = data.groupby("user_id", sort=False)
    user_mean_amt = user_grp["amount"].transform(lambda s: s.shift(1).expanding().mean())
    user_std_amt = (
        user_grp["amount"]
        .transform(lambda s: s.shift(1).expanding().std().fillna(1.0).replace(0.0, 1.0))
    )
    data["amount_to_user_mean"] = (data["amount"] / user_mean_amt.replace(0.0, np.nan)).fillna(1.0)
    data["amount_user_zscore"] = (
        (data["amount"] - user_mean_amt.fillna(data["amount"])) / user_std_amt
    ).clip(-10, 10)

    data["hour_of_day"] = data["timestamp"].dt.hour
    data["day_of_week"] = data["timestamp"].dt.day_of_week
    data["is_night"] = data["hour_of_day"].isin([0, 1, 2, 3, 4, 5]).astype(int)

    prev_ts_user = user_grp["timestamp"].shift(1)
    data["seconds_since_last_user_txn"] = (
        (data["timestamp"] - prev_ts_user).dt.total_seconds().fillna(999_999.0).clip(lower=0.0)
    )

    txn_1h, txn_24h, txn_7d, small_attempts_10m = [], [], [], []
    for _, group in data.groupby("card_id", sort=False):
        g = group.sort_values("timestamp").set_index("timestamp")
        c_1h = g["amount"].rolling("1h").count().shift(1).fillna(0.0)
        c_24h = g["amount"].rolling("24h").count().shift(1).fillna(0.0)
        c_7d = g["amount"].rolling("7D").count().shift(1).fillna(0.0)

        is_small = (g["amount"] <= config.small_amount_threshold).astype(float)
        s_10m = (
            is_small.rolling(f"{config.card_testing_window_minutes}min")
            .sum()
            .shift(1)
            .fillna(0.0)
        )

        txn_1h.append(pd.Series(c_1h.values, index=group.index))
        txn_24h.append(pd.Series(c_24h.values, index=group.index))
        txn_7d.append(pd.Series(c_7d.values, index=group.index))
        small_attempts_10m.append(pd.Series(s_10m.values, index=group.index))

    data["card_txns_1h"] = pd.concat(txn_1h).reindex(data.index).fillna(0.0)
    data["card_txns_24h"] = pd.concat(txn_24h).reindex(data.index).fillna(0.0)
    data["card_txns_7d"] = pd.concat(txn_7d).reindex(data.index).fillna(0.0)
    data["small_attempts_10m"] = pd.concat(small_attempts_10m).reindex(data.index).fillna(0.0)

    seen_merchants: dict[str, set[str]] = {}
    seen_devices: dict[str, set[str]] = {}
    seen_countries: dict[str, set[str]] = {}

    is_new_merchant, is_new_device, is_new_country, impossible_travel = [], [], [], []
    prev_lat_s = user_grp["lat"].shift(1) if "lat" in data.columns else pd.Series([np.nan] * len(data))
    prev_lon_s = user_grp["lon"].shift(1) if "lon" in data.columns else pd.Series([np.nan] * len(data))

    for idx, row in data.iterrows():
        uid = row["user_id"]
        m_set = seen_merchants.setdefault(uid, set())
        d_set = seen_devices.setdefault(uid, set())
        c_set = seen_countries.setdefault(uid, set())

        is_new_merchant.append(int(row["merchant_id"] not in m_set and len(m_set) > 0))
        is_new_device.append(int(row["device_id"] not in d_set and len(d_set) > 0))
        is_new_country.append(int(row["country"] not in c_set and len(c_set) > 0))

        curr_lat = row["lat"] if "lat" in data.columns else None
        curr_lon = row["lon"] if "lon" in data.columns else None
        impossible_travel.append(
            compute_impossible_travel_flag(
                prev_ts=prev_ts_user.loc[idx],
                curr_ts=row["timestamp"],
                prev_lat=prev_lat_s.loc[idx],
                prev_lon=prev_lon_s.loc[idx],
                curr_lat=curr_lat,
                curr_lon=curr_lon,
                max_kmh=config.max_travel_speed_kmh,
            )
        )

        m_set.add(row["merchant_id"])
        d_set.add(row["device_id"])
        c_set.add(row["country"])

    data["is_new_merchant"] = is_new_merchant
    data["is_new_device"] = is_new_device
    data["is_new_country"] = is_new_country
    data["impossible_travel"] = impossible_travel

    if "home_country" in data.columns:
        data["country_differs_from_home"] = (data["country"] != data["home_country"]).astype(int)
    else:
        data["country_differs_from_home"] = data["is_new_country"]

    mcc_grp = data.groupby("mcc", sort=False)
    data["mcc_avg_amount"] = (
        mcc_grp["amount"].transform(lambda s: s.shift(1).expanding().mean()).fillna(data["amount"].mean())
    )
    data["mcc_max_amount"] = (
        mcc_grp["amount"].transform(lambda s: s.shift(1).expanding().max()).fillna(data["amount"].max())
    )

    return data
