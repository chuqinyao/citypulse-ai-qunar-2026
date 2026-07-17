"""Train the demo probability model and print a time-split validation summary."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.features import build_feature_frame  # noqa: E402
from app.ml import MODEL_FEATURES, fit_model  # noqa: E402


def main() -> None:
    raw = pd.read_csv(ROOT / "data" / "demo" / "city_signals.csv")
    frame = build_feature_frame(raw)
    latest = frame["date"].max()
    labeled = frame[(frame["date"] <= latest - pd.Timedelta(days=30)) & frame["label_30"].notna()].copy()
    split_date = labeled["date"].quantile(0.45)
    training = labeled[labeled["date"] <= split_date]
    evaluation = labeled[labeled["date"] > split_date]
    model = HistGradientBoostingClassifier(
        learning_rate=0.07, max_iter=140, max_leaf_nodes=15,
        l2_regularization=0.8, random_state=42,
    )
    model.fit(training[MODEL_FEATURES], training["label_30"].astype(int))
    probabilities = model.predict_proba(evaluation[MODEL_FEATURES])[:, 1]
    auc = roc_auc_score(evaluation["label_30"], probabilities) if evaluation["label_30"].nunique() > 1 else None
    result = {
        "mode": "synthetic_time_split",
        "is_synthetic": True,
        "train_rows": int(len(training)),
        "validation_rows": int(len(evaluation)),
        "validation_auc": None if auc is None else round(float(auc), 3),
        "features": MODEL_FEATURES,
    }
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
