import pandas as pd

from app.scoring import WEIGHTS, score_city, window_probabilities


def sample_row(**changes):
    values = {
        "attention_growth": 0.5, "change_point_score": 2.0,
        "spread_acceleration": 0.35, "creator_diversity": 70,
        "intent_growth": 0.45, "travel_intent": 72, "content_asset": 75,
        "supply_capacity": 68, "event_signal": 74, "sentiment": 76,
        "complaint_risk": 18, "novelty": 80, "risk_score": 25,
        "price_pressure": 30, "cross_source_consistency": 1.0,
    }
    values.update(changes)
    return pd.Series(values)


def test_weights_sum_to_one():
    assert round(sum(WEIGHTS.values()), 8) == 1


def test_risk_penalty_reduces_index():
    safe = score_city(sample_row())
    risky = score_city(sample_row(risk_score=90, complaint_risk=80))
    assert risky["index"] < safe["index"]
    assert 0 <= risky["index"] <= 100


def test_probability_windows_are_ordered():
    result = window_probabilities(76, 82, 0.72)
    assert 0 <= result["7"] <= result["14"] <= result["30"] <= 1
