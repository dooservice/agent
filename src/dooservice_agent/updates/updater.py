"""One run of the root updater: check, decide, download, install, prove, or put back."""

from __future__ import annotations

import logging
from pathlib import Path
import shutil
import time

from dooservice_transport.releases import AgentVersion, ReleaseManifest

from ..errors import AgentBusyError, UpdateFailedError
from .busy import IdleWait
from .downloads import SignedDownloads
from .gitd import GitdInstall
from .health import HealthWait
from .paths import UpdaterLimits, UpdaterPaths
from .policy import UpdateDecision, UpdatePolicy
from .reports import FailedRelease, UpdaterState
from .units import Units

log = logging.getLogger(__name__)


class Updater:
    def __init__(
        self, agent_id: str, current_version: str, policy: UpdatePolicy, releases_url: str,
        early: bool = False, gitd_socket: Path = Path("/run/dooservice/gitd.sock"),
    ) -> None:
        self.agent_id = agent_id
        self.current_version = current_version
        self.policy = policy
        self.early = early
        self.downloads = SignedDownloads(releases_url)
        self.gitd = GitdInstall(self.downloads, gitd_socket)

    def decide(self, release: ReleaseManifest, requested: bool, hour: int) -> UpdateDecision:
        target = release.version
        if not AgentVersion.older(self.current_version, target):
            return UpdateDecision(install=False, reason=f"already on {self.current_version}")
        if AgentVersion.older(self.current_version, release.min_version):
            minimum = release.min_version
            return UpdateDecision(install=True, reason=f"{self.current_version} is below the minimum {minimum}")
        if requested:
            return UpdateDecision(install=True, reason="asked for from the panel")
        if FailedRelease.read() == target:
            return UpdateDecision(install=False, reason=f"{target} was rolled back here before")
        if not self.policy.automatic:
            return UpdateDecision(install=False, reason="automatic updates are off")
        if not release.reaches(self.agent_id, self.early):
            return UpdateDecision(install=False, reason=f"the rollout of {target} has not reached this server")
        if release.urgent:
            return UpdateDecision(install=True, reason=f"{target} is urgent")
        if not self.policy.in_window(hour):
            return UpdateDecision(install=False, reason="outside the maintenance window")
        return UpdateDecision(install=True, reason="inside the maintenance window")

    async def download(self, release: ReleaseManifest) -> Path:
        """The new binary, staged in the updater's own folder once its hash and version check out."""
        staged = UpdaterPaths.STAGED_BINARY
        await self.downloads.fetch(release.binary(), staged, release.version)
        reported = self.downloads.version_of(staged)
        if reported != release.version:
            staged.unlink(missing_ok=True)
            raise UpdateFailedError(f"the download says it is {reported or 'nothing'}, not {release.version}")
        return staged

    @staticmethod
    def switch_to(binary: Path) -> None:
        """Put `binary` in place in one move, rewrite the units it brings, and restart the agent."""
        binary.replace(UpdaterPaths.INSTALLED_BINARY)
        Units.rewrite()
        Units.run("restart", UpdaterLimits.SERVICE_NAME)

    async def install(self, release: ReleaseManifest) -> None:
        """Everything downloaded first, so a failed download has changed nothing, and the
        restart only once the agent is idle, so it cuts no job off."""
        staged = await self.download(release)
        gitd = await self.gitd.stage(release)
        busy = await IdleWait.until_idle()
        if busy:
            raise AgentBusyError(busy)
        shutil.copy2(UpdaterPaths.INSTALLED_BINARY, UpdaterPaths.PREVIOUS_BINARY)
        started = time.time()
        log.info("Installing %s over %s", release.version, self.current_version)
        self.switch_to(staged)
        if not await HealthWait.on(release.version, started):
            log.error("The agent did not report healthy on %s; putting %s back", release.version, self.current_version)
            restored = UpdaterPaths.UPDATER_DIR / "dooservice-agent.restored"
            shutil.copy2(UpdaterPaths.PREVIOUS_BINARY, restored)
            self.switch_to(restored)
            FailedRelease.remember(release.version)
            UpdaterState(version=release.version, failed_step="agent").write()
            put_back = self.current_version
            raise UpdateFailedError(f"{release.version} did not come up healthy and {put_back} was put back")
        FailedRelease.forget()
        log.info("The agent is healthy on %s", release.version)
        gitd_ok = gitd is None or await self.gitd.install(gitd)
        UpdaterState(version=release.version, failed_step="" if gitd_ok else "gitd").write()
