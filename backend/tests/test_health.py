from app.core.config import settings


async def test_health_returns_ok(client) -> None:
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["environment"] == settings.env
    assert "timestamp" in body


async def test_readiness_reports_services(client) -> None:
    response = await client.get("/api/v1/ready")
    assert response.status_code in (200, 503)
    body = response.json()
    assert body["status"] in ("ok", "degraded")
    names = {item["name"] for item in body["services"]}
    assert names == {"postgres", "redis"}
    for item in body["services"]:
        assert item["status"] in ("ok", "unavailable")


async def test_unknown_route_returns_centralized_error(client) -> None:
    response = await client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
