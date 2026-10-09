"""Write and sign the release manifest every agent checks before updating itself.

    uv run python scripts/sign_release.py --version 1.85.0 --sha256 <hash> --rollout 0 \
        --gitd-version 0.1.0 --gitd-sha256 <hash>

Run by the release and promote workflows with the private key in AGENT_SIGNING_KEY.
Whatever is not given is carried over from the manifest being replaced, so promoting
a release to more servers does not drop its minimum version, its canaries or the gitd
it travels with.
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
import os
from pathlib import Path
import sys

from dooservice_transport.errors import ReleaseSignatureError
from dooservice_transport.releases import (
    MANIFEST_PATH,
    PLATFORM,
    SIGNATURE_PATH,
    AgentBinary,
    AgentVersion,
    ReleaseManifest,
    ReleaseSignature,
)
import httpx
import msgspec

RELEASES_URL = "https://get.dooservice.sh"


class ReleaseManifestWriter:
    def __init__(self, arguments: argparse.Namespace) -> None:
        self.arguments = arguments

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
        min_version = arguments.min_version if arguments.min_version is not None else (
            previous.min_version if previous else ""
        )
        if AgentVersion.older(arguments.version, min_version):
            sys.exit(f"the minimum {min_version} is newer than the release {arguments.version}")
        canary = arguments.canary.split(",") if arguments.canary else (previous.canary if previous else [])
        binary = AgentBinary(path=f"agent/{arguments.version}/dooservice-agent", sha256=arguments.sha256)
        return ReleaseManifest(
            version=arguments.version,
            binaries={PLATFORM: binary},
            companions=self.companions(previous),
            min_version=min_version,
            urgent=arguments.urgent,
            rollout_percent=max(0, min(100, arguments.rollout)),
            canary=[name.strip() for name in canary if name.strip()],
            published_at=datetime.now(UTC).isoformat(timespec="seconds"),
        )

    def companions(self, previous: ReleaseManifest | None) -> dict[str, AgentBinary]:
        """The gitd this release travels with: the one given, or the one it already had."""
        arguments = self.arguments
        if arguments.gitd_version and arguments.gitd_sha256:
            path = f"gitd/{arguments.gitd_version}/dooservice-gitd"
            return {"gitd": AgentBinary(path=path, sha256=arguments.gitd_sha256)}
        if previous is not None and previous.version == arguments.version:
            return previous.companions
        return {}

    def write(self) -> None:
        seed = os.environ.get("AGENT_SIGNING_KEY", "")
        if not seed:
            sys.exit("AGENT_SIGNING_KEY is not set")
        manifest = self.build(self.current())
        document = msgspec.json.format(msgspec.json.encode(manifest), indent=2)
        output = Path(self.arguments.output)
        output.mkdir(parents=True, exist_ok=True)
        (output / "manifest.json").write_bytes(document)
        (output / "manifest.json.sig").write_text(ReleaseSignature.sign(document, seed))
        ReleaseSignature.verify(document, (output / "manifest.json.sig").read_text())
        print(document.decode())


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--rollout", type=int, default=0, help="share of servers, 0 to 100; canaries always")
    parser.add_argument("--urgent", action="store_true", help="install without waiting for the window")
    parser.add_argument("--min-version", default=None, help="oldest agent still allowed; carried over if omitted")
    parser.add_argument("--canary", default="", help="comma-separated agent ids that get it first")
    parser.add_argument("--gitd-version", default="", help="the gitd this release ships; carried over if omitted")
    parser.add_argument("--gitd-sha256", default="")
    parser.add_argument("--output", default="dist")
    return parser.parse_args()


if __name__ == "__main__":
    ReleaseManifestWriter(arguments()).write()
