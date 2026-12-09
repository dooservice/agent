"""Write and sign the manifest every server converges to.

    uv run python scripts/sign_release.py --version 1.88.0 --sha256 <hash> \
        --gitd-version 0.4.0 --gitd-sha256 <hash>
    uv run python scripts/sign_release.py --platform-images platform.toml
    uv run python scripts/sign_release.py --ring early
    uv run python scripts/sign_release.py --security
    uv run python scripts/sign_release.py --halt

Run by the release, platform and rollout workflows with the private key in
AGENT_SIGNING_KEY. A new agent or a new set of images is a new platform, `2026.10.3`, which
starts in `canary`; whatever is not given is carried over from the manifest being
replaced, so moving a platform to another ring changes nothing else about it.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

from dooservice_transport.releases import ReleaseSignature
from manifest_writer import ReleaseManifestWriter
import msgspec
from published import PublishedManifest
from release_rings import PLATFORM_FILE, RING_NAMES, RingPlan


class ReleaseSigning:
    """Signing the manifest a release, a platform or a promotion publishes."""

    @staticmethod
    def parse_arguments() -> argparse.Namespace:
        parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
        parser.add_argument("--version", default="", help="a new agent release; carried over if omitted")
        parser.add_argument("--sha256", default="")
        parser.add_argument("--gitd-version", default="", help="the gitd this release ships; carried over if omitted")
        parser.add_argument("--gitd-sha256", default="")
        parser.add_argument("--platform-images", default="", help="platform.toml, to pin its images anew")
        parser.add_argument("--images-from", default="", help="the images of an earlier platform, to go back to")
        parser.add_argument(
            "--image-notes", default="", help="docker-images' RELEASE_NOTES.md, for the notes of new builds"
        )
        parser.add_argument(
            "--changelog", default="", help="the agent's RELEASE_NOTES.md; this repository's if omitted"
        )
        parser.add_argument("--ring", default="", choices=["", *RING_NAMES], help="move the platform to this ring")
        parser.add_argument("--security", action="store_true", help="to everybody now, and nobody below this agent")
        parser.add_argument("--rings", default=str(PLATFORM_FILE), help="the platform.toml naming the canary servers")
        parser.add_argument("--halt", action="store_true", help="stop the platform where it is")
        parser.add_argument("--output", default="dist")
        return parser.parse_args()

    @staticmethod
    def sign(arguments: argparse.Namespace) -> None:
        seed = os.environ.get("AGENT_SIGNING_KEY", "")
        if not seed:
            sys.exit("AGENT_SIGNING_KEY is not set")
        previous = PublishedManifest.read()
        manifest = ReleaseManifestWriter(arguments, RingPlan.of(Path(arguments.rings))).build(previous)
        document = msgspec.json.format(msgspec.json.encode(manifest), indent=2)
        output = Path(arguments.output)
        output.mkdir(parents=True, exist_ok=True)
        (output / "manifest.json").write_bytes(document)
        (output / "manifest.json.sig").write_text(ReleaseSignature.sign(document, seed))
        ReleaseSignature.verify(document, (output / "manifest.json.sig").read_text())
        (output / "notes.md").write_text(PublishedManifest.notes(previous, manifest))
        print(document.decode())


if __name__ == "__main__":
    ReleaseSigning.sign(ReleaseSigning.parse_arguments())
