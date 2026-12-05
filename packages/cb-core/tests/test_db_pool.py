"""Pool construction: the connection class that skips asyncpg's reset query."""

from __future__ import annotations

from typing import Any

import pytest

from cb_core import db
from cb_core.settings import Settings


def test_pooled_connections_send_no_reset_query() -> None:
    """asyncpg's default release runs `pg_advisory_unlock_all(); CLOSE ALL;
    UNLISTEN *; RESET ALL` - one extra round trip per statement, because
    statements check connections out one at a time. Nothing in Cookiebot leaves
    that state behind (see `PooledConnection`), so the query is empty."""
    conn = object.__new__(db.PooledConnection)
    assert db.PooledConnection.get_reset_query(conn) == ""


async def test_init_pool_uses_the_pooled_connection_class(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}

    async def fake_create_pool(**kwargs: Any) -> object:
        seen.update(kwargs)
        return object()

    monkeypatch.setattr(db.asyncpg, "create_pool", fake_create_pool)
    monkeypatch.setattr(db, "_pool", None)
    await db.init_pool(Settings(service_name="cb-tests-pool", traces_enabled=False))
    monkeypatch.setattr(db, "_pool", None)
    assert seen["connection_class"] is db.PooledConnection
