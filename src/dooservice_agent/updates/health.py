"""Waiting for the restarted agent to say it is healthy on the version it was given."""

from __future__ import annotations

import asyncio
import time

from .paths import UpdaterLimits
from .reports import HealthReport


class HealthWait:
    @staticmethod
    async def on(version: str, since: float) -> bool:
        """Whether the agent reports `version` after `since`, before the timeout."""
        deadline = time.monotonic() + UpdaterLimits.HEALTH_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            reported, at = HealthReport.read()
            if reported == version and at >= since:
                return True
            await asyncio.sleep(UpdaterLimits.HEALTH_POLL_SECONDS)
        return False
