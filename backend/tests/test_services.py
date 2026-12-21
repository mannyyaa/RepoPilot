"""Live connectivity checks for PostgreSQL and Redis.

These tests execute real connection attempts. They are skipped, and reported as
skipped, when the backing services are not reachable (for example when Docker
is unavailable on the development host). No results are fabricated.
"""

import pytest
from sqlalchemy import text

from app.core.config import settings
from app.db.session import get_engine
from tests.conftest import postgres_reachable, redis_reachable

pytestmark = pytest.mark.skipif(
    not (postgres_reachable(settings.database_url) and redis_reachable(settings.redis_url)),
    reason="PostgreSQL and/or Redis are not reachable from this host",
)


async def test_postgres_connectivity() -> None:
    async with get_engine().connect() as conn:
        result = await conn.execute(text("SELECT 1 AS one"))
        assert result.scalar_one() == 1


async def test_redis_connectivity() -> None:
    import redis.asyncio as redis

    client = redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
    try:
        assert await client.ping() is True
    finally:
        await client.aclose()


async def test_users_table_exists_after_migrations() -> None:
    async with get_engine().connect() as conn:
        result = await conn.execute(
            text(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_name = 'users'"
            )
        )
        columns = {row[0] for row in result.fetchall()}
        assert {"id", "email", "hashed_password", "is_active"} <= columns
