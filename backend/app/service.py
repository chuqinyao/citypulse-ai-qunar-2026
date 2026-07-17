from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from .config import DATA_DIR
from .features import build_feature_frame, latest_features
from .ml import anomaly_scores, fit_model, predict_probability
from .scoring import action_plan, explanation_items, score_city, window_probabilities


class CityPulseService:
    def __init__(self, data_dir: Path = DATA_DIR):
        signal_path = data_dir / "city_signals.csv"
        profile_path = data_dir / "city_profiles.json"
        backtest_path = data_dir / "backtest_results.json"
        if not signal_path.exists() or not profile_path.exists():
            raise FileNotFoundError("演示数据缺失，请先运行 scripts/generate_demo_data.py")
        self.signals = pd.read_csv(signal_path)
        self.signals["date"] = pd.to_datetime(self.signals["date"])
        self.profiles = {item["city_id"]: item for item in json.loads(profile_path.read_text(encoding="utf-8"))}
        self.backtest = json.loads(backtest_path.read_text(encoding="utf-8")) if backtest_path.exists() else {}
        self.features = build_feature_frame(self.signals)
        latest = latest_features(self.features)
        model, detector = fit_model(self.features)
        latest["model_probability"] = predict_probability(model, latest)
        latest["anomaly_score"] = anomaly_scores(detector, latest)
        self.latest = latest
        self._cities = self._build_city_payloads()

    def _build_city_payloads(self) -> list[dict[str, Any]]:
        payloads = []
        for _, row in self.latest.iterrows():
            profile = self.profiles[row["city_id"]]
            scored = score_city(row)
            probabilities = window_probabilities(scored["index"], scored["confidence"], row["model_probability"])
            history_rows = self.features[self.features["city_id"] == row["city_id"]].tail(60)
            history = [
                {
                    "date": item.date.strftime("%Y-%m-%d"),
                    "attention": round(float(item.search_index), 1),
                    "intent": round(float(item.travel_intent), 1),
                    "event": round(float(item.event_signal), 1),
                }
                for item in history_rows.itertuples()
            ]
            risk_level = "高" if row["risk_score"] >= 62 else "中" if row["risk_score"] >= 42 else "低"
            trend = "加速上升" if row["spread_acceleration"] > 0.22 else "温和上升" if row["attention_growth"] > 0.08 else "观察"
            payloads.append({
                "rank": 0,
                "city_id": row["city_id"],
                "city_name": profile["city_name"],
                "province": profile["province"],
                "tagline": profile["tagline"],
                "citypulse_index": scored["index"],
                "confidence": scored["confidence"],
                "probabilities": probabilities,
                "trend": trend,
                "risk_level": risk_level,
                "is_synthetic": True,
                "dimensions": scored["dimensions"],
                "explanations": explanation_items(row, scored["dimensions"]),
                "action_plan": action_plan(row, scored["index"]),
                "history": history,
                "anomaly_score": round(float(row["anomaly_score"]), 3),
                "risk_penalty": scored["risk_penalty"],
                "data_as_of": row["date"].strftime("%Y-%m-%d"),
            })
        payloads.sort(key=lambda item: item["citypulse_index"], reverse=True)
        for index, payload in enumerate(payloads, start=1):
            payload["rank"] = index
        return payloads

    def list_cities(self) -> list[dict[str, Any]]:
        summary_keys = {
            "rank", "city_id", "city_name", "province", "tagline", "citypulse_index",
            "confidence", "probabilities", "trend", "risk_level", "is_synthetic",
        }
        return [{key: value for key, value in city.items() if key in summary_keys} for city in self._cities]

    def get_city(self, city_id: str) -> dict[str, Any] | None:
        return next((city for city in self._cities if city["city_id"] == city_id), None)

    def compare(self, city_ids: list[str]) -> list[dict[str, Any]]:
        return [city for city_id in city_ids if (city := self.get_city(city_id))]


@lru_cache(maxsize=1)
def get_service() -> CityPulseService:
    return CityPulseService()

