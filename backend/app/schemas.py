from typing import Any

from pydantic import BaseModel, Field


class ProbabilityWindows(BaseModel):
    seven_days: float = Field(alias="7")
    fourteen_days: float = Field(alias="14")
    thirty_days: float = Field(alias="30")

    model_config = {"populate_by_name": True}


class CitySummary(BaseModel):
    rank: int
    city_id: str
    city_name: str
    province: str
    tagline: str
    citypulse_index: float
    confidence: float
    probabilities: dict[str, float]
    trend: str
    risk_level: str
    is_synthetic: bool


class CityDetail(CitySummary):
    dimensions: dict[str, float]
    explanations: list[dict[str, Any]]
    action_plan: dict[str, Any]
    history: list[dict[str, Any]]
    anomaly_score: float
    risk_penalty: float
    data_as_of: str

