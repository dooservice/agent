"""What the agent is in the middle of, so the updater does not restart it then.

A restart ends every job the agent is running: a clone stops halfway, a backup is lost, a
shared container is left between two images. The agent therefore writes down what it is
doing each time that changes and with every heartbeat, and the updater waits for it to be
idle before restarting it.

The report is the agent's word, and the most it can do is postpone an update: it is read
without following links, only so far, and a report older than a few heartbeats is taken
as an agent that stopped writing — one that is not running anything worth waiting for.
"""

from __future__ import annotations

import asyncio
import json
import os
import time

from .paths import UpdaterLimits, UpdaterPaths


class BusyReport:
    @staticmethod
    def write(work: list[str]) -> None:
        UpdaterPaths.REQUEST_DIR.mkdir(parents=True, exist_ok=True)
        staged = UpdaterPaths.BUSY_FILE.with_suffix(".tmp")
        staged.write_text(json.dumps({"work": work, "at": time.time()}))
        os.replace(staged, UpdaterPaths.BUSY_FILE)

    @staticmethod
    def read() -> list[str]:
        """What the agent said it is doing, or nothing when it is idle or has gone quiet."""
        try:
            descriptor = os.open(UpdaterPaths.BUSY_FILE, os.O_RDONLY | os.O_NOFOLLOW)
        except OSError:
            return []
        with os.fdopen(descriptor, "rb") as report:
            content = report.read(UpdaterLimits.HEALTH_REPORT_MAX_BYTES)
        try:
            data = json.loads(content)
            fresh = time.time() - float(data["at"]) < UpdaterLimits.BUSY_STALE_SECONDS
            return [str(work) for work in data["work"]] if fresh else []
        except (ValueError, KeyError, TypeError):
            return []


class IdleWait:
    @staticmethod
    async def until_idle() -> list[str]:
        """Wait for the agent to finish what it is doing; returns what it was still doing
        when the wait ran out, or nothing once it is idle."""
        deadline = time.monotonic() + UpdaterLimits.IDLE_WAIT_SECONDS
        work = BusyReport.read()
        while work and time.monotonic() < deadline:
            await asyncio.sleep(UpdaterLimits.IDLE_POLL_SECONDS)
            work = BusyReport.read()
        return work
