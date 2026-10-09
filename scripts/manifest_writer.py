"""The manifest that replaces the published one: what changed, and everything else as it was."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path
import sys

from dooservice_transport.errors import ReleaseSignatureError
from dooservice_transport.releases import (
    MANIFEST_PATH,
    PLATFORM,
    SIGNATURE_PATH,
    AgentBinary,
    AgentVersion,
    PlatformImages,
    ReleaseManifest,
    ReleaseSignature,
    Ring,
)
import httpx
from platform_images import PlatformComposition
from release_rings import RingPlan

RELEASES_URL = "https://get.dooservice.sh"


class ReleaseManifestWriter:
    def __init__(self, arguments: argparse.Namespace) -> None:
        self.arguments = arguments
        self.now = datetime.now(UTC)

    @staticmethod
    def current() -> ReleaseManifest | None:
        """The manifest being replaced, if there is a trusted one."""
        try:
            document = httpx.get(f"{RELEASES_URL}/{MANIFEST_PATH}", timeout=30)
            signature = httpx.get(f"{RELEASES_URL}/{SIGNATURE_PATH}", timeout=30)
            document.raise_for_status()
            signature.raise_for_status()
            return ReleaseSignature.verify(document.content, signature.text)
        except (httpx.HTTPError, ReleaseSignatureError):
            return None

    def build(self, previous: ReleaseManifest | None) -> ReleaseManifest:
        arguments = self.arguments
        version = arguments.version or (previous.version if previous else "")
        if not version:
            sys.exit("there is no published release to carry over; give --version and --sha256")
        new_agent = previous is None or version != previous.version
        new_images = bool(arguments.platform_images)
        new_platform = new_agent or new_images
        min_version = arguments.min_version if arguments.min_version is not None else (
            previous.min_version if previous else ""
        )
        if AgentVersion.older(version, min_version):
            sys.exit(f"the minimum {min_version} is newer than the release {version}")
        carried = Ring.INTERNAL if new_platform or previous is None else previous.ring
        ring = Ring(arguments.ring) if arguments.ring else carried
        moved = new_platform or previous is None or ring != previous.ring
        manifest = ReleaseManifest(
            version=version,
            binaries=self.binaries(version, previous),
            companions=self.companions(version, previous),
            min_version=min_version,
            urgent=arguments.urgent,
            published_at=self.now.isoformat(timespec="seconds"),
            platform=self.now.strftime("%Y.%m.%d.%H%M") if new_platform or not previous else previous.platform,
            images=self.images(previous),
            ring_since=self.now.isoformat(timespec="seconds") if moved else previous.ring_since,
            halted=arguments.halt or bool(previous and previous.halted and not moved),
        )
        RingPlan(arguments.internal, arguments.canary).place(manifest, ring, arguments.rollout)
        return manifest

    def binaries(self, version: str, previous: ReleaseManifest | None) -> dict[str, AgentBinary]:
        if self.arguments.sha256:
            return {PLATFORM: AgentBinary(path=f"agent/{version}/dooservice-agent", sha256=self.arguments.sha256)}
        if previous is None:
            sys.exit("there is no published release to carry the binary of; give --sha256")
        return previous.binaries

    def companions(self, version: str, previous: ReleaseManifest | None) -> dict[str, AgentBinary]:
        """The gitd this release travels with: the one given, or the one it already had."""
        arguments = self.arguments
        if arguments.gitd_version and arguments.gitd_sha256:
            path = f"gitd/{arguments.gitd_version}/dooservice-gitd"
            return {"gitd": AgentBinary(path=path, sha256=arguments.gitd_sha256)}
        if previous is not None and previous.version == version:
            return previous.companions
        return {}

    def images(self, previous: ReleaseManifest | None) -> PlatformImages:
        if not self.arguments.platform_images:
            return previous.images if previous else PlatformImages()
        resolved = PlatformComposition.resolve(Path(self.arguments.platform_images), self.now.strftime("%Y%m%d-%H%M"))
        return PlatformComposition.keep_names(resolved, previous.images if previous else PlatformImages())
