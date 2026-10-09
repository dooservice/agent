"""What the agent and the updater leave each other on disk.

Nothing the agent's user writes is trusted by the updater beyond its existence: the
request carries no data, and the health report is read without following links and only
for the version it names. What the updater writes, the agent reads to report.
"""

from __future__ import annotations

from datetime import UTC, datetime
import json
import os
import time

import msgspec

from .paths import UpdaterLimits, UpdaterPaths


class HealthReport:
    """The agent saying, after each heartbeat it sent, which version it is."""

    @staticmethod
    def write(version: str) -> None:
        UpdaterPaths.REQUEST_DIR.mkdir(parents=True, exist_ok=True)
        staged = UpdaterPaths.HEALTH_FILE.with_suffix(".tmp")
        staged.write_text(json.dumps({"version": version, "at": time.time()}))
        os.replace(staged, UpdaterPaths.HEALTH_FILE)

    @staticmethod
    def read() -> tuple[str, float]:
        """The version and time last reported, or nothing when there is no report."""
        try:
            descriptor = os.open(UpdaterPaths.HEALTH_FILE, os.O_RDONLY | os.O_NOFOLLOW)
        except OSError:
            return "", 0.0
        with os.fdopen(descriptor, "rb") as report:
            content = report.read(UpdaterLimits.HEALTH_REPORT_MAX_BYTES)
        try:
            data = json.loads(content)
            return str(data["version"]), float(data["at"])
        except (ValueError, KeyError, TypeError):
            return "", 0.0


class UpdateRequest:
    """The panel's "update now", left where the updater's path unit is watching."""

    @staticmethod
    def write() -> None:
        UpdaterPaths.REQUEST_DIR.mkdir(parents=True, exist_ok=True)
        UpdaterPaths.REQUEST_FILE.write_text(datetime.now(UTC).isoformat())

    @staticmethod
    def take() -> bool:
        """Whether there was a request, removing it so the path unit does not fire again."""
        try:
            UpdaterPaths.REQUEST_FILE.unlink()
        except FileNotFoundError:
            return False
        return True


class FailedRelease:
    """The release this server rolled back from, so it is not retried every hour."""

    @staticmethod
    def read() -> str:
        try:
            return UpdaterPaths.FAILED_FILE.read_text().strip()
        except OSError:
            return ""

    @staticmethod
    def remember(version: str) -> None:
        UpdaterPaths.FAILED_FILE.write_text(version)

    @staticmethod
    def forget() -> None:
        UpdaterPaths.FAILED_FILE.unlink(missing_ok=True)


class UpdaterState(msgspec.Struct):
    """The updater's last word: why it is not installing, and what it put back."""

    version: str = ""
    blocked_by: str = ""
    failed_step: str = ""

    def write(self) -> None:
        UpdaterPaths.UPDATER_DIR.mkdir(mode=0o755, parents=True, exist_ok=True)
        UpdaterPaths.STATE_FILE.write_bytes(msgspec.json.encode(self))

    @staticmethod
    def read() -> UpdaterState:
        try:
            return msgspec.json.decode(UpdaterPaths.STATE_FILE.read_bytes(), type=UpdaterState)
        except (OSError, msgspec.DecodeError):
            return UpdaterState()
