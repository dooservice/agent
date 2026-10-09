"""gitd, the binary that travels with the agent, put in place and proved.

It is downloaded with the agent, before anything changes, and installed once the agent
is healthy on the release it came with. A gitd that does not answer on its socket after
the restart is replaced by the one it replaced; the agent does its git itself meanwhile,
so this is reported and never stops the update.
"""

from __future__ import annotations

import asyncio
import logging
import os
from pathlib import Path
import shutil
import time

from dooservice_git.gitd import GitdClient
from dooservice_transport.releases import ReleaseManifest
import httpx

from ..errors import UpdateFailedError
from .downloads import SignedDownloads
from .paths import UpdaterLimits, UpdaterPaths
from .units import Units

log = logging.getLogger(__name__)


class GitdInstall:
    def __init__(self, downloads: SignedDownloads, socket: Path) -> None:
        self.downloads = downloads
        self.socket = socket

    async def stage(self, release: ReleaseManifest) -> Path | None:
        """The gitd of `release`, staged, or nothing when the one in place is it already."""
        companion = release.companions.get("gitd")
        if companion is None or self.downloads.sha256_of(UpdaterPaths.GITD_BINARY) == companion.sha256:
            return None
        try:
            await self.downloads.fetch(companion, UpdaterPaths.GITD_STAGED, release.version)
        except (httpx.HTTPError, OSError) as failed:
            raise UpdateFailedError(f"the gitd of {release.version} could not be downloaded: {failed}") from failed
        if not self.downloads.version_of(UpdaterPaths.GITD_STAGED):
            raise UpdateFailedError(f"the gitd of {release.version} does not run")
        return UpdaterPaths.GITD_STAGED

    async def install(self, staged: Path) -> bool:
        """Whether gitd answers on the staged binary. When it does not, the previous one is back."""
        had_previous = UpdaterPaths.GITD_BINARY.exists()
        if had_previous:
            shutil.copy2(UpdaterPaths.GITD_BINARY, UpdaterPaths.GITD_PREVIOUS)
        os.replace(staged, UpdaterPaths.GITD_BINARY)
        Units.rewrite()
        if Units.run("enable", UpdaterLimits.GITD_SERVICE) and await self.restarted():
            log.info("gitd is answering on its new binary")
            return True
        log.error("gitd did not answer on its new binary")
        if had_previous:
            os.replace(UpdaterPaths.GITD_PREVIOUS, UpdaterPaths.GITD_BINARY)
            await self.restarted()
        return False

    async def restarted(self) -> bool:
        if not Units.run("restart", UpdaterLimits.GITD_SERVICE):
            return False
        deadline = time.monotonic() + UpdaterLimits.GITD_HEALTH_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            if await GitdClient(self.socket).info() is not None:
                return True
            await asyncio.sleep(UpdaterLimits.HEALTH_POLL_SECONDS)
        return False

    async def ensure(self, release: ReleaseManifest) -> bool:
        """For an agent already on `release`: its gitd in place. Whether that went well."""
        try:
            staged = await self.stage(release)
        except UpdateFailedError as failed:
            log.error("%s; the agent does its git itself meanwhile", failed)
            return False
        return staged is None or await self.install(staged)
