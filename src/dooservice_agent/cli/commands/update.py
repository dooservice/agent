"""update commands — the root updater and what drives it."""

from __future__ import annotations

import asyncio
from importlib.metadata import version
import logging
from pathlib import Path
import sys

import cyclopts

from dooservice_sdk.platform.early import EarlyUpdates
from dooservice_sdk.platform.schedule import ScheduleFile

from ...config import AgentConfig
from ...errors import UpdateFailedError
from ...updates import FailedRelease, HealthReport, Updater, UpdateRequest, UpdateRun
from ..errors import ExitCode
from ..output import output

log = logging.getLogger(__name__)

app = cyclopts.App(name="update", help="Check for and install new agent releases")


class UpdateCommands:
    """Updating the agent."""

    @staticmethod
    @app.command
    def run(*, config: Path | None = None, now: bool = False) -> None:
        """Check the signed release and install it if this server is due. Run by the update timer as root.

        What it says at the end goes through `logging`, already loaded, and not through the
        console: by then this process may have replaced its own executable, and a PyInstaller
        binary reads the modules it has not imported yet from that file — the new one, at the
        old offsets — so importing anything new fails with a zlib error after a good install.

        Args:
            config: Path to the agent.toml config file.
            now:    Install the current release now, as the panel's "update" does.
        """
        logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s", stream=sys.stdout)
        agent_config = AgentConfig.load(config)
        updater = Updater(
            agent_id=agent_config.resolve_agent_id(),
            current_version=version("dooservice-agent"),
            schedule=ScheduleFile(agent_config.sdk.data_dir).read(),
            releases_url=agent_config.releases_url,
            early=EarlyUpdates(agent_config.sdk.data_dir).enabled(),
            orchestrator=agent_config.orchestrator_url,
            gitd_socket=agent_config.sdk.gitd_socket,
        )
        requested = UpdateRequest.take() or now
        try:
            decision = asyncio.run(UpdateRun(updater).run(requested))
        except UpdateFailedError as failure:
            log.error("%s", failure)
            sys.exit(ExitCode.GENERAL_ERROR)
        log.info("%s", decision.reason)

    @staticmethod
    @app.command
    def request() -> None:
        """Ask the updater to install the current release now, without waiting for the window."""
        UpdateRequest.write()
        output.success("Update requested; follow it with: journalctl -u dooservice-agent-update -f")

    @staticmethod
    @app.command
    def status() -> None:
        """Show the installed version, the last one reported healthy and any release rolled back."""
        reported, _ = HealthReport.read()
        output.info(f"Installed: {version('dooservice-agent')}")
        output.info(f"Reported healthy: {reported or 'not yet'}")
        failed = FailedRelease.read()
        if failed:
            output.warn(f"Rolled back from: {failed}")
