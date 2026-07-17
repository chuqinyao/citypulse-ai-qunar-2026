from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .config import DATA_UPDATED_AT, DEMO_MODE, DISCLAIMER
from .service import CityPulseService, get_service


app = FastAPI(
    title="CityPulse AI API",
    description="小城旅游热度早期信号与业务行动演示 API",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "demo_mode": DEMO_MODE}


@app.get("/api/meta")
def meta() -> dict:
    return {
        "project": "热城先知 CityPulse AI",
        "demo_mode": DEMO_MODE,
        "is_synthetic": True,
        "data_updated_at": DATA_UPDATED_AT,
        "disclaimer": DISCLAIMER,
        "method": "多源滚动特征 + 变点/异常检测 + 梯度提升概率 + 可解释评分",
    }


@app.get("/api/cities")
def cities(service: CityPulseService = Depends(get_service)) -> list[dict]:
    return service.list_cities()


@app.get("/api/cities/{city_id}")
def city(city_id: str, service: CityPulseService = Depends(get_service)) -> dict:
    payload = service.get_city(city_id)
    if payload is None:
        raise HTTPException(status_code=404, detail="city not found")
    return payload


@app.get("/api/compare")
def compare(ids: list[str] = Query(default=[]), service: CityPulseService = Depends(get_service)) -> list[dict]:
    if not 1 <= len(ids) <= 4:
        raise HTTPException(status_code=422, detail="choose 1 to 4 cities")
    return service.compare(ids)


@app.get("/api/backtest")
def backtest(service: CityPulseService = Depends(get_service)) -> dict:
    return service.backtest

