"""update commands — the root updater and what drives it."""

from __future__ import annotations

import asyncio
from importlib.metadata import version
import logging
from pathlib import Path
import sys

import cyclopts

from ...config import AgentConfig
from ...errors import UpdateFailedError
from ...updates import FailedRelease, HealthReport, Updater, UpdateRequest
from ..errors import ExitCode
from ..output import output

app = cyclopts.App(name="update", help="Check for and install new agent releases")


@app.command
def run(*, config: Path | None = None, now: bool = False) -> None:
    """Check the signed release and install it if this server is due. Run by the update timer as root.

    Args:
        config: Path to the agent.toml config file.
        now:    Install the current release now, as the panel's "update" does.
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", stream=sys.stdout)
    agent_config = AgentConfig.load(config)
    updater = Updater(
        agent_id=agent_config.resolve_agent_id(),
        current_version=version("dooservice-agent"),
        policy=agent_config.updates,
        releases_url=agent_config.releases_url,
    )
    requested = UpdateRequest.take() or now
    try:
        decision = asyncio.run(updater.run(requested))
    except UpdateFailedError as failure:
        output.error(str(failure))
        sys.exit(ExitCode.GENERAL_ERROR)
    output.info(decision.reason)


@app.command
def request() -> None:
    """Ask the updater to install the current release now, without waiting for the window."""
    UpdateRequest.write()
    output.success("Update requested; follow it with: journalctl -u dooservice-agent-update -f")


@app.command
def status() -> None:
    """Show the installed version, the last one reported healthy and any release rolled back."""
    reported, _ = HealthReport.read()
    output.info(f"Installed: {version('dooservice-agent')}")
    output.info(f"Reported healthy: {reported or 'not yet'}")
    failed = FailedRelease.read()
    if failed:
        output.warn(f"Rolled back from: {failed}")
