import socket

import httpx
import pytest

from app.main import app


def _port_open(host: str, port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


def postgres_reachable(database_url: str) -> bool:
    host, port = _host_port(database_url, default_port=5432)
    return _port_open(host, port)


def redis_reachable(redis_url: str) -> bool:
    host, port = _host_port(redis_url, default_port=6379)
    return _port_open(host, port)


def _host_port(url: str, default_port: int) -> tuple[str, int]:
    remainder = url.split("://", 1)[1]
    authority = remainder.split("/", 1)[0].split("@")[-1]
    if ":" in authority:
        host, port = authority.rsplit(":", 1)
        return host, int(port)
    return authority, default_port
