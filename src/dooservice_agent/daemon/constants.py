"""The daemon's rhythms: backup rounds, the update window, shutdown, and the version it announces."""

from __future__ import annotations

from importlib.metadata import version

ROUND_SECONDS = 3600
FIRST_ROUND_AFTER_SECONDS = 300

AGENT_VERSION = version("dooservice-agent")

GIGABYTE = 1024**3

WINDOW_OPENING_MARGIN_SECONDS = 30

BACKUP_HOUR = 3
BACKUP_MINUTE = 0
#: Nightly backups spread over this many minutes after the hour, each environment always at
#: the same minute, so they do not all start together.
BACKUP_SPREAD_MINUTES = 50
SHUTDOWN_GRACE_SECONDS = 120

#: Where the orchestrator gives Connect's public key, and how often it is asked again.
CONNECT_KEY_PATH = "/api/v2/connect/public-key"
CONNECT_KEY_SECONDS = 3600
CONNECT_KEY_TIMEOUT_SECONDS = 30
