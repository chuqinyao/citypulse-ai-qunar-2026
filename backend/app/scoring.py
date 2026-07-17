from __future__ import annotations

import math
from typing import Any

import numpy as np
import pandas as pd


WEIGHTS = {
    "early_attention": 0.16,
    "spread_acceleration": 0.15,
    "travel_intent": 0.18,
    "unique_content": 0.10,
    "capacity": 0.16,
    "event_trigger": 0.10,
    "reputation": 0.10,
    "novelty": 0.05,
}

DIMENSION_LABELS = {
    "early_attention": "早期关注",
    "spread_acceleration": "传播加速度",
    "travel_intent": "旅游转化意图",
    "unique_content": "独特内容资产",
    "capacity": "交通住宿承载",
    "event_trigger": "事件触发",
    "reputation": "用户口碑",
    "novelty": "新颖度校正",
}


def _clip(value: float) -> float:
    return round(float(np.clip(value, 0, 100)), 1)


def score_dimensions(row: pd.Series) -> dict[str, float]:
    return {
        "early_attention": _clip(45 + row["attention_growth"] * 50 + row["change_point_score"] * 6),
        "spread_acceleration": _clip(42 + row["spread_acceleration"] * 55 + row["creator_diversity"] * 0.18),
        "travel_intent": _clip(35 + row["intent_growth"] * 58 + row["travel_intent"] * 0.34),
        "unique_content": _clip(row["creator_diversity"] * 0.58 + row["content_asset"] * 0.42),
        "capacity": _clip(row["supply_capacity"]),
        "event_trigger": _clip(row["event_signal"]),
        "reputation": _clip(row["sentiment"] - row["complaint_risk"] * 0.25 + 18),
        "novelty": _clip(row["novelty"]),
    }


def score_city(row: pd.Series) -> dict[str, Any]:
    dimensions = score_dimensions(row)
    positive = sum(dimensions[key] * weight for key, weight in WEIGHTS.items())
    risk_penalty = min(20.0, max(0.0, (row["risk_score"] - 35) * 0.28))
    index = _clip(positive - risk_penalty)
    consistency = float(row["cross_source_consistency"])
    confidence = _clip(50 + consistency * 25 + min(row["change_point_score"], 4) * 4 - risk_penalty * 0.4)
    return {
        "index": index,
        "dimensions": dimensions,
        "risk_penalty": round(risk_penalty, 1),
        "confidence": confidence,
    }


def window_probabilities(index: float, confidence: float, model_probability: float) -> dict[str, float]:
    transparent_prior = 1.0 / (1.0 + math.exp(-(index - 58.0) / 8.5))
    blended = np.clip(model_probability * 0.62 + transparent_prior * 0.38, 0.02, 0.96)
    uncertainty = (100 - confidence) / 100
    return {
        "7": round(float(np.clip(blended * (0.54 - uncertainty * 0.08), 0.01, 0.88)), 3),
        "14": round(float(np.clip(blended * (0.76 - uncertainty * 0.05), 0.02, 0.92)), 3),
        "30": round(float(np.clip(blended, 0.03, 0.96)), 3),
    }


def explanation_items(row: pd.Series, dimensions: dict[str, float]) -> list[dict[str, Any]]:
    ranked = sorted(dimensions.items(), key=lambda item: item[1] * WEIGHTS[item[0]], reverse=True)
    items = []
    narratives = {
        "early_attention": f"搜索与内容短周期同步抬升，鲁棒变点分 {row['change_point_score']:.1f}",
        "spread_acceleration": f"传播加速度 {row['spread_acceleration']:.2f}，创作者多样性 {row['creator_diversity']:.0f}",
        "travel_intent": f"攻略、票务、住宿等旅游意图增长 {row['intent_growth'] * 100:.0f}%",
        "unique_content": "地方内容资产与非头部创作者扩散形成可复用题材",
        "capacity": f"交通住宿综合承载 {row['supply_capacity']:.0f}/100",
        "event_trigger": f"公开事件触发信号 {row['event_signal']:.0f}/100",
        "reputation": f"口碑 {row['sentiment']:.0f}/100，投诉风险 {row['complaint_risk']:.0f}/100",
        "novelty": "历史惯性热度较低，新颖度校正避免热门城市垄断榜单",
    }
    for key, score in ranked[:4]:
        items.append({
            "feature": key,
            "label": DIMENSION_LABELS[key],
            "score": score,
            "contribution": round(score * WEIGHTS[key], 1),
            "reason": narratives[key],
        })
    return items


def action_plan(row: pd.Series, index: float) -> dict[str, Any]:
    level = "L3 准备" if index >= 72 else "L2 验证" if index >= 60 else "L1 观察"
    actions = [
        "建立城市专题监测词包，按日核验搜索、内容与旅游意图是否持续同向",
        "小流量上线攻略与搜索承接页，跟踪点击到酒店/交通查询的转化",
        "访谈当地酒店和目的地商户，核实周末库存、接待容量与价格纪律",
    ]
    if index >= 72:
        actions.append("协调交通与住宿供给预案，按 7-14 天窗口分阶段释放资源")
    risks = []
    if row["price_pressure"] >= 55:
        risks.append("住宿价格压力偏高，需监控临时涨价与退改投诉")
    if row["complaint_risk"] >= 38:
        risks.append("负面口碑出现抬升，营销前需人工复核服务问题")
    if row["supply_capacity"] < 58:
        risks.append("承载能力不足，不建议集中引流或制造稀缺感")
    if not risks:
        risks.append("当前无高等级风险，仍需监测天气、拥堵和价格异常")
    return {
        "level": level,
        "window": "未来 7-14 天" if index >= 68 else "未来 14-30 天",
        "actions": actions,
        "avoid": "不以单一热度截图立项；不在承载不足时集中投放；不承诺未经核验的价格与库存。",
        "risks": risks,
    }

