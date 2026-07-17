from __future__ import annotations

import numpy as np
import pandas as pd


FEATURE_COLUMNS = [
    "attention_growth",
    "spread_acceleration",
    "intent_growth",
    "cross_source_consistency",
    "supply_capacity",
    "event_signal",
    "sentiment",
    "novelty",
    "change_point_score",
    "risk_score",
]


def _safe_growth(current: pd.Series, previous: pd.Series) -> pd.Series:
    return ((current + 1.0) / (previous + 1.0) - 1.0).clip(-1.0, 4.0)


def build_feature_frame(signals: pd.DataFrame) -> pd.DataFrame:
    """Create leakage-safe rolling features using only each row and its past."""
    required = {
        "date", "city_id", "content_volume", "search_index", "travel_intent",
        "hotel_supply", "transport_supply", "price_pressure", "event_signal",
        "sentiment", "complaint_risk", "baseline_popularity",
    }
    missing = required.difference(signals.columns)
    if missing:
        raise ValueError(f"missing signal columns: {sorted(missing)}")

    frame = signals.copy()
    frame["date"] = pd.to_datetime(frame["date"])
    frame = frame.sort_values(["city_id", "date"]).reset_index(drop=True)
    grouped = frame.groupby("city_id", group_keys=False)

    for col in ["content_volume", "search_index", "travel_intent"]:
        frame[f"{col}_r7"] = grouped[col].transform(
            lambda s: s.rolling(7, min_periods=4).mean()
        )
        frame[f"{col}_p7"] = grouped[f"{col}_r7"].shift(7)
        frame[f"{col}_growth"] = _safe_growth(frame[f"{col}_r7"], frame[f"{col}_p7"])

    frame["attention_growth"] = (
        frame["content_volume_growth"] * 0.45 + frame["search_index_growth"] * 0.55
    )
    previous_growth = frame.groupby("city_id")["attention_growth"].shift(7)
    frame["spread_acceleration"] = (frame["attention_growth"] - previous_growth).clip(-2, 3)
    frame["intent_growth"] = frame["travel_intent_growth"]
    frame["cross_source_consistency"] = (
        (frame["content_volume_growth"] > 0).astype(float)
        + (frame["search_index_growth"] > 0).astype(float)
        + (frame["travel_intent_growth"] > 0).astype(float)
    ) / 3.0
    frame["supply_capacity"] = (
        frame["hotel_supply"] * 0.48
        + frame["transport_supply"] * 0.42
        + (100 - frame["price_pressure"]) * 0.10
    )
    frame["novelty"] = (100 - frame["baseline_popularity"]).clip(0, 100)

    baseline = grouped["search_index"].transform(
        lambda s: s.shift(7).rolling(28, min_periods=14).median()
    )
    mad = grouped["search_index"].transform(
        lambda s: s.shift(7).rolling(28, min_periods=14).apply(
            lambda x: float(np.median(np.abs(x - np.median(x)))), raw=True
        )
    )
    frame["change_point_score"] = (
        (frame["search_index_r7"] - baseline) / (1.4826 * mad + 1.0)
    ).clip(-4, 8)
    frame["risk_score"] = (
        frame["complaint_risk"] * 0.55 + frame["price_pressure"] * 0.45
    ).clip(0, 100)

    frame[FEATURE_COLUMNS] = frame[FEATURE_COLUMNS].replace([np.inf, -np.inf], np.nan)
    frame[FEATURE_COLUMNS] = frame.groupby("city_id")[FEATURE_COLUMNS].transform(
        lambda s: s.ffill().fillna(0)
    )
    return frame


def latest_features(feature_frame: pd.DataFrame) -> pd.DataFrame:
    latest_date = feature_frame["date"].max()
    return feature_frame.loc[feature_frame["date"] == latest_date].copy()

