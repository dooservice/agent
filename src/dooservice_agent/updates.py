"""Keeping the agent current without anybody logging into the server.

Two halves with different privileges. The agent runs as its own user and cannot
replace its binary or restart itself; all it does is report that it is healthy and,
when the panel asks, leave a request file. The updater is a root service started by
a timer every hour and by that file appearing; it reads the signed release manifest,
decides, installs, restarts the agent, waits to hear it is healthy on the new
version, and puts the old binary back when it does not.

Nothing the agent's user writes is trusted by the updater beyond its existence: the
request carries no data, and the health report is read without following links and
only for the version it names. What gets installed comes from the signed manifest.

The manifest also names the gitd the agent travels with. It is installed once the agent
runs the release it came with, whenever its hash is not the one in place, and a gitd
that will not install is reported and left: the agent does its git itself without it.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
import hashlib
import json
import logging
import os
from pathlib import Path
import shutil
import subprocess
import time

from dooservice_transport.errors import ReleaseSignatureError
from dooservice_transport.releases import (
    MANIFEST_PATH,
    SIGNATURE_PATH,
    AgentBinary,
    AgentVersion,
    ReleaseManifest,
    ReleaseSignature,
)
import httpx
import msgspec

from dooservice_models import DEFAULT_DATA_DIR

from .errors import UpdateFailedError

log = logging.getLogger(__name__)

SERVICE_NAME = "dooservice-agent"
INSTALLED_BINARY = Path("/usr/local/bin/dooservice-agent")
PREVIOUS_BINARY = Path("/usr/local/bin/dooservice-agent.previous")
REQUEST_DIR = DEFAULT_DATA_DIR / "update"
REQUEST_FILE = REQUEST_DIR / "request"
HEALTH_FILE = REQUEST_DIR / "health.json"
UPDATER_DIR = Path("/var/lib/dooservice-updater")
FAILED_FILE = UPDATER_DIR / "failed"
STAGED_BINARY = UPDATER_DIR / "dooservice-agent.staged"
GITD_SERVICE = "dooservice-gitd"
GITD_BINARY = Path("/usr/local/bin/dooservice-gitd")
GITD_STAGED = UPDATER_DIR / "dooservice-gitd.staged"
HEALTH_TIMEOUT_SECONDS = 180
HEALTH_POLL_SECONDS = 3
HEALTH_REPORT_MAX_BYTES = 4096
DOWNLOAD_TIMEOUT_SECONDS = 300


class UpdatePolicy(msgspec.Struct, frozen=True):
    """When this server takes a new release on its own.

    `automatic` off leaves only the updates the platform makes mandatory. The window
    is in the server's local time, start included and end excluded, and may wrap past
    midnight; an urgent release does not wait for it.
    """

    automatic: bool = True
    window_start_hour: int = 2
    window_end_hour: int = 5

    def in_window(self, hour: int) -> bool:
        if self.window_start_hour <= self.window_end_hour:
            return self.window_start_hour <= hour < self.window_end_hour
        return hour >= self.window_start_hour or hour < self.window_end_hour


class HealthReport:
    """The agent saying, after each heartbeat it sent, which version it is."""

    @staticmethod
    def write(version: str) -> None:
        REQUEST_DIR.mkdir(parents=True, exist_ok=True)
        staged = HEALTH_FILE.with_suffix(".tmp")
        staged.write_text(json.dumps({"version": version, "at": time.time()}))
        os.replace(staged, HEALTH_FILE)

    @staticmethod
    def read() -> tuple[str, float]:
        """The version and time last reported, or nothing when there is no report."""
        try:
            descriptor = os.open(HEALTH_FILE, os.O_RDONLY | os.O_NOFOLLOW)
        except OSError:
            return "", 0.0
        with os.fdopen(descriptor, "rb") as report:
            content = report.read(HEALTH_REPORT_MAX_BYTES)
        try:
            data = json.loads(content)
            return str(data["version"]), float(data["at"])
        except (ValueError, KeyError, TypeError):
            return "", 0.0


class UpdateRequest:
    """The panel's "update now", left where the updater's path unit is watching."""

    @staticmethod
    def write() -> None:
        REQUEST_DIR.mkdir(parents=True, exist_ok=True)
        REQUEST_FILE.write_text(datetime.now(UTC).isoformat())

    @staticmethod
    def take() -> bool:
        """Whether there was a request, removing it so the path unit does not fire again."""
        try:
            REQUEST_FILE.unlink()
        except FileNotFoundError:
            return False
        return True


class FailedRelease:
    """The release this server rolled back from, so it is not retried every hour."""

    @staticmethod
    def read() -> str:
        try:
            return FAILED_FILE.read_text().strip()
        except OSError:
            return ""

    @staticmethod
    def remember(version: str) -> None:
        FAILED_FILE.write_text(version)

    @staticmethod
    def forget() -> None:
        FAILED_FILE.unlink(missing_ok=True)


class UpdateDecision(msgspec.Struct, frozen=True):
    install: bool
    reason: str


class Updater:
    """One run of the root updater: check, decide, install, prove, or roll back."""

    def __init__(self, agent_id: str, current_version: str, policy: UpdatePolicy, releases_url: str) -> None:
        self.agent_id = agent_id
        self.current_version = current_version
        self.policy = policy
        self.releases_url = releases_url.rstrip("/")

    async def fetch_manifest(self) -> ReleaseManifest:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            document = await client.get(f"{self.releases_url}/{MANIFEST_PATH}")
            signature = await client.get(f"{self.releases_url}/{SIGNATURE_PATH}")
        document.raise_for_status()
        signature.raise_for_status()
        return ReleaseSignature.verify(document.content, signature.text)

    def decide(self, release: ReleaseManifest, requested: bool, hour: int) -> UpdateDecision:
        target = release.version
        if not AgentVersion.older(self.current_version, target):
            return UpdateDecision(install=False, reason=f"already on {self.current_version}")
        if AgentVersion.older(self.current_version, release.min_version):
            reason = f"{self.current_version} is below the minimum {release.min_version}"
            return UpdateDecision(install=True, reason=reason)
        if requested:
            return UpdateDecision(install=True, reason="asked for from the panel")
        if FailedRelease.read() == target:
            return UpdateDecision(install=False, reason=f"{target} was rolled back here before")
        if not self.policy.automatic:
            return UpdateDecision(install=False, reason="automatic updates are off")
        if not release.reaches(self.agent_id):
            return UpdateDecision(install=False, reason=f"the rollout of {target} has not reached this server")
        if release.urgent:
            return UpdateDecision(install=True, reason=f"{target} is urgent")
        if not self.policy.in_window(hour):
            return UpdateDecision(install=False, reason="outside the maintenance window")
        return UpdateDecision(install=True, reason="inside the maintenance window")

    async def download(self, release: ReleaseManifest) -> Path:
        """The new binary, staged in the updater's own folder once its hash and version check out."""
        await self.fetch_signed(release.binary(), STAGED_BINARY, release.version)
        reported = self.version_of(STAGED_BINARY)
        if reported != release.version:
            STAGED_BINARY.unlink(missing_ok=True)
            raise UpdateFailedError(f"the download says it is {reported or 'nothing'}, not {release.version}")
        return STAGED_BINARY

    async def fetch_signed(self, binary: AgentBinary, staged_at: Path, release: str) -> None:
        """A binary the manifest names, staged once its hash is the signed one."""
        UPDATER_DIR.mkdir(mode=0o755, parents=True, exist_ok=True)
        digest = hashlib.sha256()
        async with (
            httpx.AsyncClient(timeout=DOWNLOAD_TIMEOUT_SECONDS, follow_redirects=True) as client,
            client.stream("GET", f"{self.releases_url}/{binary.path}") as response,
        ):
            response.raise_for_status()
            with staged_at.open("wb") as staged:
                async for chunk in response.aiter_bytes():
                    digest.update(chunk)
                    staged.write(chunk)
        if digest.hexdigest() != binary.sha256:
            staged_at.unlink(missing_ok=True)
            raise UpdateFailedError(f"the download of {binary.path} for {release} does not match the signed hash")
        staged_at.chmod(0o755)

    async def ensure_gitd(self, release: ReleaseManifest) -> None:
        """Put the gitd this release travels with in place, when it is not there already."""
        companion = release.companions.get("gitd")
        if companion is None or sha256_of(GITD_BINARY) == companion.sha256:
            return
        try:
            await self.fetch_signed(companion, GITD_STAGED, release.version)
            if not self.version_of(GITD_STAGED):
                raise UpdateFailedError(f"the gitd of {release.version} does not run")
            os.replace(GITD_STAGED, GITD_BINARY)
        except (httpx.HTTPError, OSError, UpdateFailedError) as failed:
            log.error("gitd was not installed, the agent does its git itself meanwhile: %s", failed)
            return
        rewrite_units()
        for action in ("enable", "restart"):
            done = subprocess.run(
                ["systemctl", action, GITD_SERVICE], capture_output=True, text=True, timeout=120, check=False
            )
            if done.returncode != 0:
                log.error("systemctl %s %s failed: %s", action, GITD_SERVICE, done.stderr.strip())
                return
        log.info("gitd of %s installed", release.version)

    @staticmethod
    def version_of(binary: Path) -> str:
        try:
            completed = subprocess.run(
                [str(binary), "--version"], capture_output=True, text=True, timeout=60, check=True
            )
        except (OSError, subprocess.SubprocessError):
            return ""
        return completed.stdout.strip()

    @staticmethod
    def switch_to(binary: Path) -> None:
        """Put `binary` in place in one move, rewrite the units it brings, and restart the agent."""
        os.replace(binary, INSTALLED_BINARY)
        rewrite_units()
        subprocess.run(["systemctl", "restart", SERVICE_NAME], capture_output=True, timeout=120, check=False)

    @staticmethod
    async def healthy_on(version: str, since: float) -> bool:
        """Whether the agent reports `version` after `since`, before the timeout."""
        deadline = time.monotonic() + HEALTH_TIMEOUT_SECONDS
        while time.monotonic() < deadline:
            reported, at = HealthReport.read()
            if reported == version and at >= since:
                return True
            await asyncio.sleep(HEALTH_POLL_SECONDS)
        return False

    async def install(self, release: ReleaseManifest) -> None:
        staged = await self.download(release)
        shutil.copy2(INSTALLED_BINARY, PREVIOUS_BINARY)
        started = time.time()
        log.info("Installing %s over %s", release.version, self.current_version)
        self.switch_to(staged)
        if await self.healthy_on(release.version, started):
            FailedRelease.forget()
            log.info("The agent is healthy on %s", release.version)
            await self.ensure_gitd(release)
            return
        log.error("The agent did not report healthy on %s; putting %s back", release.version, self.current_version)
        restored = UPDATER_DIR / "dooservice-agent.restored"
        shutil.copy2(PREVIOUS_BINARY, restored)
        self.switch_to(restored)
        FailedRelease.remember(release.version)
        raise UpdateFailedError(f"{release.version} did not come up healthy and {self.current_version} was put back")

    async def run(self, requested: bool) -> UpdateDecision:
        try:
            release = await self.fetch_manifest()
        except (httpx.HTTPError, ReleaseSignatureError) as unreachable:
            raise UpdateFailedError(f"could not read a trusted release manifest: {unreachable}") from unreachable
        decision = self.decide(release, requested, datetime.now().astimezone().hour)
        log.info("Update check: %s", decision.reason)
        if decision.install:
            await self.install(release)
        elif self.current_version == release.version:
            await self.ensure_gitd(release)
        return decision


def rewrite_units() -> None:
    """The units the installed agent brings, gitd's among them, written again.

    Done before gitd is enabled too, and not only when the agent changes: a server whose
    agent arrived by another path has the binary and not the unit to start it with. When
    it fails, what it said is logged rather than lost.
    """
    done = subprocess.run(
        [str(INSTALLED_BINARY), "agent", "install"], capture_output=True, text=True, timeout=120, check=False
    )
    if done.returncode != 0:
        log.error("agent install failed: %s", (done.stderr or done.stdout).strip())


def sha256_of(path: Path) -> str:
    """The hash of a file, or nothing when it is not there."""
    try:
        with path.open("rb") as file:
            return hashlib.file_digest(file, "sha256").hexdigest()
    except OSError:
        return ""
