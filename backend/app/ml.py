from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, IsolationForest

from .features import FEATURE_COLUMNS


MODEL_FEATURES = FEATURE_COLUMNS + [
    "creator_diversity", "content_asset", "travel_intent", "price_pressure",
]


def fit_model(frame: pd.DataFrame) -> tuple[HistGradientBoostingClassifier | None, IsolationForest | None]:
    latest = frame["date"].max()
    train = frame[(frame["date"] <= latest - pd.Timedelta(days=30)) & frame["label_30"].notna()].copy()
    if train.empty or train["label_30"].nunique() < 2:
        return None, None
    cutoff = train["date"].quantile(0.82)
    fit_rows = train[train["date"] <= cutoff]
    model = HistGradientBoostingClassifier(
        learning_rate=0.07, max_iter=140, max_leaf_nodes=15, l2_regularization=0.8,
        random_state=42,
    )
    model.fit(fit_rows[MODEL_FEATURES], fit_rows["label_30"].astype(int))
    detector = IsolationForest(contamination=0.08, random_state=42)
    detector.fit(fit_rows[MODEL_FEATURES])
    return model, detector


def predict_probability(model: HistGradientBoostingClassifier | None, rows: pd.DataFrame) -> np.ndarray:
    if model is None:
        raw = (
            rows["attention_growth"] * 0.7 + rows["intent_growth"] * 0.8
            + rows["change_point_score"] * 0.12 + rows["event_signal"] / 150
        )
        return 1 / (1 + np.exp(-(raw - 1.0)))
    return model.predict_proba(rows[MODEL_FEATURES])[:, 1]


def anomaly_scores(detector: IsolationForest | None, rows: pd.DataFrame) -> np.ndarray:
    if detector is None:
        return np.clip(rows["change_point_score"].to_numpy() / 5, 0, 1)
    decision = -detector.decision_function(rows[MODEL_FEATURES])
    low, high = float(decision.min()), float(decision.max())
    return np.zeros_like(decision) if high == low else (decision - low) / (high - low)

