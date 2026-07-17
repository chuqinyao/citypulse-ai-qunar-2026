from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_and_meta():
    assert client.get("/api/health").json()["status"] == "ok"
    meta = client.get("/api/meta").json()
    assert meta["demo_mode"] is True
    assert meta["is_synthetic"] is True


def test_city_endpoints():
    cities = client.get("/api/cities")
    assert cities.status_code == 200
    payload = cities.json()
    assert len(payload) >= 8
    assert all(city["is_synthetic"] for city in payload)
    detail = client.get(f"/api/cities/{payload[0]['city_id']}")
    assert detail.status_code == 200
    assert len(detail.json()["history"]) == 60


def test_unknown_city_returns_404():
    assert client.get("/api/cities/not-a-city").status_code == 404

