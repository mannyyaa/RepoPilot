import logging
import time
from datetime import UTC, datetime

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import text

from app.core.config import settings
from app.db.session import get_engine

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


class ServiceStatus(BaseModel):
    name: str
    status: str
    latency_ms: float | None = None
    detail: str | None = None


class HealthResponse(BaseModel):
    status: str
    environment: str
    version: str
    timestamp: str


class ReadyResponse(BaseModel):
    status: str
    services: list[ServiceStatus]


async def _check_postgres() -> ServiceStatus:
    started = time.perf_counter()
    try:
        async with get_engine().connect() as conn:
            await conn.execute(text("SELECT 1"))
        return ServiceStatus(
            name="postgres",
            status="ok",
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )
    except Exception as exc:
        logger.warning("postgres_ready_check_failed: %s", exc)
        return ServiceStatus(name="postgres", status="unavailable", detail=str(exc))


async def _check_redis() -> ServiceStatus:
    import redis.asyncio as redis

    started = time.perf_counter()
    client = redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
    try:
        await client.ping()
        return ServiceStatus(
            name="redis",
            status="ok",
            latency_ms=round((time.perf_counter() - started) * 1000, 2),
        )
    except Exception as exc:
        logger.warning("redis_ready_check_failed: %s", exc)
        return ServiceStatus(name="redis", status="unavailable", detail=str(exc))
    finally:
        await client.aclose()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Liveness probe: process is up and serving requests."""
    return HealthResponse(
        status="ok",
        environment=settings.env,
        version="0.1.0",
        timestamp=datetime.now(UTC).isoformat(),
    )


@router.get(
    "/ready",
    response_model=ReadyResponse,
    responses={503: {"description": "One or more backing services are unavailable"}},
)
async def ready() -> JSONResponse:
    """Readiness probe: PostgreSQL and Redis must be reachable."""
    services = [await _check_postgres(), await _check_redis()]
    all_ok = all(item.status == "ok" for item in services)
    return JSONResponse(
        content=ReadyResponse(
            status="ok" if all_ok else "degraded", services=services
        ).model_dump(mode="json"),
        status_code=status.HTTP_200_OK if all_ok else status.HTTP_503_SERVICE_UNAVAILABLE,
    )
