"""The signed manifest, and the binaries it names, from the release host."""

from __future__ import annotations

import hashlib
from pathlib import Path
import subprocess

from dooservice_transport.releases import MANIFEST_PATH, SIGNATURE_PATH, AgentBinary, ReleaseManifest, ReleaseSignature
import httpx

from ..errors import UpdateFailedError
from .paths import UpdaterLimits, UpdaterPaths


class SignedDownloads:
    def __init__(self, releases_url: str) -> None:
        self.releases_url = releases_url.rstrip("/")

    async def manifest(self) -> ReleaseManifest:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            document = await client.get(f"{self.releases_url}/{MANIFEST_PATH}")
            signature = await client.get(f"{self.releases_url}/{SIGNATURE_PATH}")
        document.raise_for_status()
        signature.raise_for_status()
        return ReleaseSignature.verify(document.content, signature.text)

    async def fetch(self, binary: AgentBinary, staged_at: Path, release: str) -> None:
        """A binary the manifest names, staged once its hash is the signed one."""
        UpdaterPaths.UPDATER_DIR.mkdir(mode=0o755, parents=True, exist_ok=True)
        digest = hashlib.sha256()
        async with (
            httpx.AsyncClient(timeout=UpdaterLimits.DOWNLOAD_TIMEOUT_SECONDS, follow_redirects=True) as client,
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
    def sha256_of(path: Path) -> str:
        """The hash of a file, or nothing when it is not there."""
        try:
            with path.open("rb") as file:
                return hashlib.file_digest(file, "sha256").hexdigest()
        except OSError:
            return ""
