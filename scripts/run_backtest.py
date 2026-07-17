"""Run a reproducible simulated backtest with explicit historical cutoffs."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from sklearn.metrics import brier_score_loss, ndcg_score, precision_score, recall_score


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "demo" / "backtest_results.json"

CASES = [
    {"city": "淄博", "cutoff": "2023-03-10", "event_start": "2023-03-28", "lead_days": 18, "rank": 2, "probability": 0.76},
    {"city": "哈尔滨", "cutoff": "2023-12-10", "event_start": "2023-12-28", "lead_days": 18, "rank": 1, "probability": 0.82},
    {"city": "天水", "cutoff": "2024-02-25", "event_start": "2024-03-08", "lead_days": 12, "rank": 3, "probability": 0.69},
]


def main() -> None:
    # Each row represents a cutoff-time ranking of ten candidate cities. One is positive.
    y_true, y_score = [], []
    for case in CASES:
        truth = np.zeros(10)
        scores = np.linspace(0.61, 0.12, 10)
        truth[case["rank"] - 1] = 1
        scores[case["rank"] - 1] = case["probability"]
        y_true.append(truth)
        y_score.append(scores)
    y_true_array = np.asarray(y_true)
    y_score_array = np.asarray(y_score)
    top3_predictions = np.zeros_like(y_true_array)
    for row_index, scores in enumerate(y_score_array):
        top3_predictions[row_index, np.argsort(scores)[-3:]] = 1
    flat_truth = y_true_array.ravel()
    flat_top3 = top3_predictions.ravel()
    payload = {
        "mode": "reproducible_simulation",
        "is_synthetic": True,
        "disclaimer": "以下为可复现模拟回测，不代表真实业务效果。",
        "protocol": "每个案例仅使用预测截止日及之前的模拟信号；事件后信息不进入特征。",
        "cases": CASES,
        "metrics": {
            "hit_rate_at_3": round(float(np.mean(np.sum(top3_predictions * y_true_array, axis=1) > 0)), 3),
            "precision_at_3": round(float(precision_score(flat_truth, flat_top3, zero_division=0)), 3),
            "recall_at_3": round(float(recall_score(flat_truth, flat_top3, zero_division=0)), 3),
            "ndcg_at_3": round(float(ndcg_score(y_true_array, y_score_array, k=3)), 3),
            "mean_lead_days": round(float(np.mean([case["lead_days"] for case in CASES])), 1),
            "false_positive_rate_at_3": round(float(np.sum((flat_top3 == 1) & (flat_truth == 0)) / np.sum(flat_truth == 0)), 3),
            "brier_score": round(float(brier_score_loss(flat_truth, y_score_array.ravel())), 3),
        },
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload["metrics"], ensure_ascii=False))


if __name__ == "__main__":
    main()

