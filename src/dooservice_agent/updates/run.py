"""What the update timer runs every hour, and the panel's "update now" runs at once."""

from __future__ import annotations

import logging
import shutil

from dooservice_transport.errors import ReleaseSignatureError
from dooservice_transport.releases import ReleaseManifest
import httpx

from ..errors import AgentBusyError, UpdateFailedError
from .lock import UpdaterLock
from .paths import UpdaterLimits, UpdaterPaths
from .policy import UpdateDecision
from .reports import UpdateRequest, UpdaterState
from .updater import Updater

log = logging.getLogger(__name__)


class UpdateRun:
    def __init__(self, updater: Updater) -> None:
        self.updater = updater

    async def run(self, requested: bool) -> UpdateDecision:
        with UpdaterLock():
            return await self.locked(requested)

    async def locked(self, requested: bool) -> UpdateDecision:
        updater = self.updater
        try:
            release = await updater.downloads.manifest()
        except (httpx.HTTPError, ReleaseSignatureError) as unreachable:
            raise UpdateFailedError(f"could not read a trusted release manifest: {unreachable}") from unreachable
        decision = updater.decide(release, requested)
        log.info("Update check: %s", decision.reason)
        if decision.install:
            blocked = self.room_left()
            if blocked:
                UpdaterState(version=release.version, blocked_by=blocked).write()
                return UpdateDecision(install=False, reason=f"postponed until there is room ({blocked})")
            try:
                await updater.install(release)
            except AgentBusyError as busy:
                return self.postponed(release, busy, requested)
        elif updater.current_version == release.version:
            await self.keep_gitd(updater, release)
        return decision

    @staticmethod
    def postponed(release: ReleaseManifest, busy: AgentBusyError, requested: bool) -> UpdateDecision:
        """Not now: the agent is in the middle of something. A request from the panel is
        put back, so the updater tries again as soon as this run ends; otherwise the
        next round of the timer does."""
        UpdaterState(version=release.version, blocked_by=f"busy: {', '.join(busy.work)}").write()
        if requested:
            UpdateRequest.write()
        return UpdateDecision(install=False, reason=f"postponed: {busy}")

    @staticmethod
    def room_left() -> str:
        """Why there is no room to stage a release, or nothing when there is."""
        UpdaterPaths.UPDATER_DIR.mkdir(mode=0o755, parents=True, exist_ok=True)
        free = shutil.disk_usage(UpdaterPaths.UPDATER_DIR).free
        return "" if free >= UpdaterLimits.MIN_FREE_BYTES else f"disk: {free // 1024**2} MB free"

    @staticmethod
    async def keep_gitd(updater: Updater, release: ReleaseManifest) -> None:
        """The gitd of the release in place, unless it was put back on this release already."""
        state = UpdaterState.read()
        if state.version == release.version and state.failed_step == "gitd":
            return
        healthy = await updater.gitd.ensure(release)
        UpdaterState(version=release.version, failed_step="" if healthy else "gitd").write()
