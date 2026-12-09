"""Where the updater keeps things, and how long it waits. Class attributes, so a test
can lay the server out under a temporary folder."""

from __future__ import annotations

from pathlib import Path

from dooservice_models import DEFAULT_DATA_DIR


class UpdaterPaths:
    INSTALLED_BINARY = Path("/usr/local/bin/dooservice-agent")
    PREVIOUS_BINARY = Path("/usr/local/bin/dooservice-agent.previous")
    GITD_BINARY = Path("/usr/local/bin/dooservice-gitd")
    GITD_PREVIOUS = Path("/usr/local/bin/dooservice-gitd.previous")
    REQUEST_DIR = DEFAULT_DATA_DIR / "update"
    REQUEST_FILE = REQUEST_DIR / "request"
    HEALTH_FILE = REQUEST_DIR / "health.json"
    BUSY_FILE = REQUEST_DIR / "busy.json"
    UPDATER_DIR = Path("/var/lib/dooservice-updater")
    FAILED_FILE = UPDATER_DIR / "failed"
    STATE_FILE = UPDATER_DIR / "state.json"
    STAGED_BINARY = UPDATER_DIR / "dooservice-agent.staged"
    GITD_STAGED = UPDATER_DIR / "dooservice-gitd.staged"
    LOCK_NAME = "lock"


class UpdaterLimits:
    SERVICE_NAME = "dooservice-agent"
    GITD_SERVICE = "dooservice-gitd"
    HEALTH_TIMEOUT_SECONDS = 180
    GITD_HEALTH_TIMEOUT_SECONDS = 60
    HEALTH_POLL_SECONDS = 3
    HEALTH_REPORT_MAX_BYTES = 4096
    DOWNLOAD_TIMEOUT_SECONDS = 300
    MIN_FREE_BYTES = 1024**3
    IDLE_WAIT_SECONDS = 1200
    IDLE_POLL_SECONDS = 10
    BUSY_STALE_SECONDS = 180
