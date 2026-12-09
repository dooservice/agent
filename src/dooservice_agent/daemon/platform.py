"""The images and shared containers of this server, kept on the published platform.

The agent's half of an update, beside the root updater's: it reads the same signed manifest
every hour and as the maintenance window opens, and hands it to the SDK's convergence, which
downloads first and changes nothing outside the window unless the platform is urgent. A
platform asked for with «update now» is taken ahead of its ring, and its window then applies
even with automatic updates off. A server just installed, with no platform and no
environment yet, takes the published one at once: there is nothing on it to wait for. What
it found is what the heartbeat reports, with the agent and gitd as the updater left them.
"""

from __future__ import annotations

import asyncio
import logging

from dooservice_transport.errors import ReleaseSignatureError
from dooservice_transport.protocol.server_state import GitdState, PlatformState
from dooservice_transport.releases import AgentVersion
import httpx

from dooservice_db_agent import EnvironmentRepository
from dooservice_sdk import DooServiceSDK
from dooservice_sdk.console import ConsoleManager
from dooservice_sdk.platform.convergence import PlatformConvergence
from dooservice_sdk.platform.early import EarlyUpdates
from dooservice_sdk.platform.report import ConvergenceRequest
from dooservice_sdk.platform.requested import RequestedPlatform
from dooservice_sdk.platform.schedule import ScheduleFile, UpdateClock

from ..config import AgentConfig
from ..updates.downloads import SignedDownloads
from .constants import AGENT_VERSION
from .heartbeat_platform import HeartbeatPlatform
from .next_round import NextRound

log = logging.getLogger(__name__)


class PlatformWatcher:
    def __init__(self, config: AgentConfig, agent_id: str, sdk: DooServiceSDK, consoles: ConsoleManager) -> None:
        self.config = config
        self.agent_id = agent_id
        self.orchestrator = config.orchestrator_url
        self.sdk = sdk
        self.convergence = PlatformConvergence(sdk, consoles)
        self.downloads = SignedDownloads(config.releases_url)
        self.early = EarlyUpdates(config.sdk.data_dir)
        self.schedule = ScheduleFile(config.sdk.data_dir)
        self.requested = RequestedPlatform(config.sdk.data_dir)
        self.lock = asyncio.Lock()
        self.asked: asyncio.Task | None = None

    async def run(self) -> None:
        while True:
            try:
                await self.round()
            except Exception:
                log.exception("Could not bring this server to the published platform")
            await asyncio.sleep(NextRound(self.schedule.read()).seconds())

    async def round(self) -> PlatformState:
        try:
            release = await self.downloads.manifest()
        except (httpx.HTTPError, ReleaseSignatureError):
            log.warning("Could not read a trusted release manifest; the platform waits for the next round")
            return self.convergence.state
        schedule = self.schedule.read()
        asked = self.requested.covers(release.platform) and release.in_fleet(self.orchestrator)
        async with self.lock:
            first = await self.first_platform()
            return await self.convergence.converge(
                ConvergenceRequest(
                    release=release,
                    reached=first or asked or release.reaches(self.agent_id, self.early.enabled(), self.orchestrator),
                    agent_ready=not AgentVersion.older(AGENT_VERSION, release.version),
                    in_window=first or ((schedule.automatic or asked) and UpdateClock(schedule).in_maintenance()),
                )
            )

    async def first_platform(self) -> bool:
        """Whether this server never took a platform and runs nothing it could cut."""
        return not self.sdk.pins.platform and not await EnvironmentRepository.list_all()

    async def take_now(self) -> None:
        """«Update now» takes the published platform without waiting for its ring."""
        try:
            release = await self.downloads.manifest()
        except (httpx.HTTPError, ReleaseSignatureError):
            log.warning("Could not read the manifest to take its platform now; it waits for its ring")
            return
        self.requested.set(release.platform)
        self.asked = asyncio.create_task(self.round())

    async def shared_now(self) -> PlatformState:
        """The shared containers now, when the panel asked: then a round, which says where the
        rest stands. The environments' images still wait for a deploy or the window."""
        async with self.lock:
            await self.convergence.shared_now()
        return await self.round()

    def state(self, gitd: GitdState) -> PlatformState:
        return HeartbeatPlatform.of(self.convergence.state, gitd, self.early.enabled(), self.schedule.read())

    async def live_state(self, gitd: GitdState) -> PlatformState:
        """As `state`, with each environment's image measured now; the last round's if Docker fails."""
        try:
            await self.convergence.live()
        except Exception:
            log.warning("Could not measure the environments' images; the heartbeat keeps the last round's")
        return self.state(gitd)
