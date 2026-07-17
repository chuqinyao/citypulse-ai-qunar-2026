import pandas as pd

from app.features import build_feature_frame


def test_features_use_past_only():
    dates = pd.date_range("2026-01-01", periods=45)
    rows = []
    for index, date in enumerate(dates):
        rows.append({
            "date": date, "city_id": "x", "content_volume": 10 + index,
            "search_index": 20 + index, "travel_intent": 15 + index,
            "hotel_supply": 70, "transport_supply": 60, "price_pressure": 20,
            "event_signal": 30, "sentiment": 70, "complaint_risk": 15,
            "baseline_popularity": 20,
        })
    frame = pd.DataFrame(rows)
    before = build_feature_frame(frame.iloc[:35]).iloc[-1]
    after = build_feature_frame(frame.assign(search_index=lambda x: x.search_index.where(x.index < 35, 999))).iloc[34]
    assert before["attention_growth"] == after["attention_growth"]


def test_missing_columns_raise_clear_error():
    try:
        build_feature_frame(pd.DataFrame({"date": []}))
    except ValueError as error:
        assert "missing signal columns" in str(error)
    else:
        raise AssertionError("expected ValueError")

