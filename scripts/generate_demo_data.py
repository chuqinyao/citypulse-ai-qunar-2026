"""Generate deterministic, clearly labeled synthetic city-day signals."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "demo"
END_DATE = pd.Timestamp("2026-07-18")

CITIES = [
    ("yanji", "延吉", "吉林", "边境风味与朝鲜族文化", 18, 77, 13),
    ("rongcheng", "荣成", "山东", "海岸慢游与渔家体验", 16, 73, 19),
    ("mangshi", "芒市", "云南", "热带小城与民族美食", 24, 68, 9),
    ("jingdezhen", "景德镇", "江西", "陶瓷青年创作与夜游", 32, 65, 24),
    ("anji", "安吉", "浙江", "竹海度假与县域生活方式", 35, 78, 35),
    ("liuzhou", "柳州", "广西", "工业城市与地方味觉", 46, 71, 16),
    ("kaifeng", "开封", "河南", "宋韵夜游与市井美食", 52, 75, 31),
    ("xuancheng", "宣城", "安徽", "山水诗意与皖南周末游", 14, 69, 21),
    ("dunhuang", "敦煌", "甘肃", "丝路文化与大漠季节景观", 61, 59, 39),
    ("chizhou", "池州", "安徽", "生态山水与轻度假", 12, 66, 28),
    ("jiangyou", "江油", "四川", "诗歌文化与川味小城", 15, 64, 17),
    ("quanzhou", "泉州", "福建", "世遗街巷与闽南文化", 66, 80, 44),
]


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-x))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20260718)
    dates = pd.date_range(END_DATE - pd.Timedelta(days=179), END_DATE, freq="D")
    profiles, rows = [], []
    for position, (city_id, name, province, tagline, baseline, capacity, risk) in enumerate(CITIES):
        event_offset = [9, 18, 6, 25, 42, 15, 35, 12, 48, 21, 7, 55][position]
        event_date = END_DATE + pd.Timedelta(days=event_offset)
        past_event_date = END_DATE - pd.Timedelta(days=138 - position * 5)
        profiles.append({
            "city_id": city_id, "city_name": name, "province": province,
            "tagline": tagline, "baseline_popularity": baseline,
            "is_synthetic": True,
        })
        phase = rng.uniform(0, 2 * np.pi)
        days_to_event = (event_date - dates).days.to_numpy()
        current_pre_signal = sigmoid((34 - days_to_event) / 7.2)
        past_distance = (dates - (past_event_date - pd.Timedelta(days=8))).days.to_numpy()
        historical_wave = np.exp(-np.square(past_distance / 13.0))
        pre_signal = np.clip(current_pre_signal + historical_wave * 0.86, 0, 1.25)
        season = 3.5 * np.sin(np.arange(len(dates)) / 14 + phase)
        noise = rng.normal(0, 1.6, len(dates))
        content = 22 + baseline * 0.42 + season + pre_signal * (47 - position * 1.3) + noise * 1.8
        search = 20 + baseline * 0.48 + season * 0.8 + pre_signal * (43 - position * 1.0) + noise
        intent = 19 + baseline * 0.22 + pre_signal * (52 - position * 0.9) + noise * 0.7
        event = 18 + pre_signal * (62 - position * 1.6) + rng.normal(0, 2.0, len(dates))
        price_pressure = 18 + risk * 0.45 + pre_signal * max(4, 28 - capacity * 0.22) + rng.normal(0, 1.5, len(dates))
        complaint = 10 + risk * 0.5 + pre_signal * max(1, 17 - capacity * 0.16) + rng.normal(0, 1.3, len(dates))
        sentiment = 59 + (position % 4) * 3 + pre_signal * 15 - complaint * 0.08 + rng.normal(0, 1.5, len(dates))
        hotel = capacity + rng.normal(0, 2.2, len(dates)) - pre_signal * 8
        transport = capacity - 5 + rng.normal(0, 2.0, len(dates)) - pre_signal * 5
        diversity = 46 + pre_signal * (36 - position * 0.8) + rng.normal(0, 2, len(dates))
        content_asset = 58 + (position % 5) * 4 + rng.normal(0, 1.2, len(dates))

        for i, date in enumerate(dates):
            until_event = (event_date - date).days
            until_past_event = (past_event_date - date).days
            def future_label(horizon: int) -> int:
                return int(0 < until_event <= horizon or 0 < until_past_event <= horizon)
            rows.append({
                "date": date.strftime("%Y-%m-%d"), "city_id": city_id, "city_name": name,
                "content_volume": round(max(1, content[i]), 3),
                "creator_diversity": round(float(np.clip(diversity[i], 0, 100)), 3),
                "content_asset": round(float(np.clip(content_asset[i], 0, 100)), 3),
                "search_index": round(max(1, search[i]), 3),
                "travel_intent": round(float(np.clip(intent[i], 0, 100)), 3),
                "hotel_supply": round(float(np.clip(hotel[i], 0, 100)), 3),
                "transport_supply": round(float(np.clip(transport[i], 0, 100)), 3),
                "price_pressure": round(float(np.clip(price_pressure[i], 0, 100)), 3),
                "event_signal": round(float(np.clip(event[i], 0, 100)), 3),
                "sentiment": round(float(np.clip(sentiment[i], 0, 100)), 3),
                "complaint_risk": round(float(np.clip(complaint[i], 0, 100)), 3),
                "baseline_popularity": baseline,
                "label_7": future_label(7),
                "label_14": future_label(14),
                "label_30": future_label(30),
                "is_synthetic": True,
            })
    pd.DataFrame(rows).to_csv(OUT / "city_signals.csv", index=False)
    (OUT / "city_profiles.json").write_text(
        json.dumps(profiles, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"generated {len(rows)} synthetic rows for {len(profiles)} cities")


if __name__ == "__main__":
    main()
