"""The images and shared containers of this server, kept on the published platform.

The agent's half of an update, beside the root updater's: it reads the same signed
manifest every hour and hands it to the SDK's convergence, which downloads first and
changes nothing outside the window unless the platform is urgent. What it found is what
the heartbeat reports, with the agent and gitd added as the updater left them.
"""

from __future__ import annotations

import asyncio
from importlib.metadata import version
import logging

from dooservice_transport.errors import ReleaseSignatureError
from dooservice_transport.protocol.server_state import ComponentState, ConvergenceState, GitdState, PlatformState
from dooservice_transport.releases import AgentVersion
import httpx
import msgspec

from dooservice_models.constants import PLATFORM_CHECK_SECONDS
from dooservice_sdk import DooServiceSDK
from dooservice_sdk.console import ConsoleManager
from dooservice_sdk.platform.convergence import PlatformConvergence
from dooservice_sdk.platform.early import EarlyUpdates
from dooservice_sdk.platform.report import ConvergenceRequest
from dooservice_sdk.platform.schedule import ScheduleFile, UpdateClock

from ..config import AgentConfig
from ..updates import FailedRelease, UpdaterState
from ..updates.downloads import SignedDownloads

log = logging.getLogger(__name__)

AGENT_VERSION = version("dooservice-agent")


class PlatformWatcher:
    def __init__(self, config: AgentConfig, agent_id: str, sdk: DooServiceSDK, consoles: ConsoleManager) -> None:
        self.config = config
        self.agent_id = agent_id
        self.convergence = PlatformConvergence(sdk, consoles)
        self.downloads = SignedDownloads(config.releases_url)
        self.early = EarlyUpdates(config.sdk.data_dir)
        self.schedule = ScheduleFile(config.sdk.data_dir)
        self.lock = asyncio.Lock()

    async def run(self) -> None:
        while True:
            try:
                await self.round()
            except Exception:
                log.exception("Could not bring this server to the published platform")
            await asyncio.sleep(PLATFORM_CHECK_SECONDS)

    async def round(self) -> PlatformState:
        try:
            release = await self.downloads.manifest()
        except (httpx.HTTPError, ReleaseSignatureError):
            log.warning("Could not read a trusted release manifest; the platform waits for the next round")
            return self.convergence.state
        schedule = self.schedule.read()
        async with self.lock:
            return await self.convergence.converge(ConvergenceRequest(
                release=release,
                reached=release.reaches(self.agent_id, self.early.enabled()),
                agent_ready=not AgentVersion.older(AGENT_VERSION, release.version),
                in_window=schedule.automatic and UpdateClock(schedule).in_maintenance(),
            ))

    def state(self, gitd: GitdState) -> PlatformState:
        """The last round, with the agent and gitd as this process and the updater see them.
        Everything else goes as the round left it: a field added to the report reaches the
        heartbeat without being copied here by hand."""
        report = self.convergence.state
        updater = UpdaterState.read()
        failed_agent = bool(FailedRelease.read()) and AgentVersion.older(AGENT_VERSION, FailedRelease.read())
        components = dict(report.components)
        components["agent"] = ComponentState(running=AGENT_VERSION, healthy=not failed_agent)
        components["gitd"] = ComponentState(
            running=gitd.version, healthy=bool(gitd.version) or not gitd.installed,
        )
        failed_step = report.failed_step or ("agent" if failed_agent else "") or updater.failed_step
        return msgspec.structs.replace(
            report,
            state=ConvergenceState.FAILED if failed_step else report.state,
            failed_step=failed_step,
            blocked_by=report.blocked_by or updater.blocked_by,
            components=components,
            early=self.early.enabled(),
            schedule=self.schedule.read(),
            system_timezone=UpdateClock.system_timezone(),
        )
