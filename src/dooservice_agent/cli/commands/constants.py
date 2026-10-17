"""What the agent's commands install and print: its systemd units, the gitd service and the colours of a report."""

from __future__ import annotations

from pathlib import Path

from dooservice_agent.constants import TEMPLATES_DIR
from dooservice_sdk.platform.inventory import ImageStanding

REMOUNT_COLOURS = {
    "rebuilt": "green",
    "already mounted": "dim",
    "no container": "yellow",
    "failed": "red",
}

IMAGE_COLOURS = {
    ImageStanding.PINNED: "green",
    ImageStanding.PREVIOUS: "cyan",
    ImageStanding.IN_USE: "yellow",
    ImageStanding.LEFT_OVER: "dim",
}

SERVICE_NAME = "dooservice-agent"
UNIT_PATH = Path(f"/etc/systemd/system/{SERVICE_NAME}.service")
SERVICE_USER = "dooservice"
UNIT_TEMPLATE = TEMPLATES_DIR / f"{SERVICE_NAME}.service"
UPDATER_NAME = f"{SERVICE_NAME}-update"
UPDATER_UNITS = (f"{UPDATER_NAME}.service", f"{UPDATER_NAME}.timer", f"{UPDATER_NAME}.path")
SYSTEMD_DIR = Path("/etc/systemd/system")
GITD_NAME = "dooservice-gitd"
GITD_CONFIG = Path("/etc/dooservice/gitd.toml")
DEFAULT_GITD_SOCKET = Path("/run/dooservice/gitd.sock")
