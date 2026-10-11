"""The manifest that replaces the published one: what changed, and everything else as it was."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path
import sys

from dooservice_transport.releases import (
    PLATFORM,
    AgentBinary,
    AgentVersion,
    PlatformImages,
    ReleaseManifest,
    Ring,
)
from manifest_notes import ManifestNotes
import msgspec
from platform_images import PlatformComposition
from release_rings import RingPlan


class PlatformName:
    """`2026.10.3`: the year, the month and the how-many-th platform of that month.

    Counted from the published one, which carries the last number given: a platform named
    the old way, `2026.10.09.0737`, starts its month at one.
    """

    @staticmethod
    def after(previous: ReleaseManifest | None, now: datetime) -> str:
        month = now.strftime("%Y.%m")
        parts = previous.platform.split(".") if previous else []
        counted = len(parts) == 3 and ".".join(parts[:2]) == month and parts[2].isdigit()
        return f"{month}.{int(parts[2]) + 1 if counted else 1}"


class ReleaseManifestWriter:
    def __init__(self, arguments: argparse.Namespace, rings: RingPlan) -> None:
        self.arguments = arguments
        self.rings = rings
        self.now = datetime.now(UTC)

    def build(self, previous: ReleaseManifest | None) -> ReleaseManifest:
        arguments = self.arguments
        version = arguments.version or (previous.version if previous else "")
        if not version:
            sys.exit("there is no published release to carry over; give --version and --sha256")
        new_platform = (
            previous is None or version != previous.version or bool(arguments.platform_images or arguments.images_from)
        )
        min_version = self.min_version(version, previous)
        ring = self.ring(previous, new_platform)
        moved = new_platform or previous is None or ring != previous.ring
        if new_platform or previous is None:
            platform, made = PlatformName.after(previous, self.now), self.now.isoformat(timespec="seconds")
        else:
            platform, made = previous.platform, previous.platform_at
        images = self.images(previous)
        manifest = ReleaseManifest(
            version=version,
            binaries=self.binaries(version, previous),
            companions=self.companions(version, previous),
            min_version=min_version,
            urgent=arguments.security,
            published_at=self.now.isoformat(timespec="seconds"),
            platform=platform,
            platform_at=made,
            images=images,
            ring_since=previous.ring_since if previous and not moved else self.now.isoformat(timespec="seconds"),
            halted=arguments.halt or bool(previous and previous.halted and not moved),
            notes=ManifestNotes.for_manifest(arguments, previous, version, images, platform),
        )
        self.rings.place(manifest, ring)
        return manifest

    def ring(self, previous: ReleaseManifest | None, new_platform: bool) -> Ring:
        """A security fix goes to everybody; going back stays where the bad images got, so
        every server that took them takes the earlier ones; a new platform starts in canary;
        anything else goes where it is asked, or stays."""
        if self.arguments.security:
            return Ring.ALL
        if self.arguments.ring:
            return RingPlan.named(self.arguments.ring)
        if previous is not None and (self.arguments.images_from or not new_platform):
            return previous.ring
        return Ring.CANARY

    def min_version(self, version: str, previous: ReleaseManifest | None) -> str:
        """A security fix makes its own agent the oldest allowed; otherwise the published minimum stays."""
        minimum = version if self.arguments.security else (previous.min_version if previous else "")
        if AgentVersion.older(version, minimum):
            sys.exit(f"the minimum {minimum} is newer than the release {version}")
        return minimum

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
        """The published images, carried over — an agent release never changes them; the
        images of `platform.toml` resolved now; or those of a platform being gone back to."""
        if self.arguments.images_from:
            return msgspec.json.decode(Path(self.arguments.images_from).read_bytes(), type=PlatformImages)
        if not self.arguments.platform_images:
            return previous.images if previous else PlatformImages()
        resolved = PlatformComposition.resolve(Path(self.arguments.platform_images), self.now.strftime("%Y%m%d"))
        return PlatformComposition.keep_names(resolved, previous.images if previous else PlatformImages())
