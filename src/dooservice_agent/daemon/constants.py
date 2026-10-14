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
SHUTDOWN_GRACE_SECONDS = 120
