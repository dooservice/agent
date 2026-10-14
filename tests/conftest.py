"""What the agent's tests share."""

from __future__ import annotations

from collections.abc import AsyncIterator

import pytest_asyncio

from dooservice_db_agent.db import AgentDatabase


@pytest_asyncio.fixture
async def db() -> AsyncIterator[None]:
    """The agent's own database, in memory and migrated."""
    await AgentDatabase.init_db("sqlite://:memory:")
    yield
    await AgentDatabase.close_db()
