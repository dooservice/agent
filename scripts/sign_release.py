"""Write and sign the manifest every server converges to.

    uv run python scripts/sign_release.py --version 1.88.0 --sha256 <hash> \
        --gitd-version 0.1.0 --gitd-sha256 <hash> --platform-images platform.toml
    uv run python scripts/sign_release.py --platform-images platform.toml
    uv run python scripts/sign_release.py --ring canary
    uv run python scripts/sign_release.py --halt

Run by the release, platform, promote and rollout workflows with the private key in
AGENT_SIGNING_KEY. A new agent or a new set of images is a new platform, which starts in
the `internal` ring; whatever is not given is carried over from the manifest being
replaced, so moving a platform to another ring changes nothing else about it.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

from dooservice_transport.releases import ReleaseSignature, Ring
from manifest_writer import ReleaseManifestWriter
import msgspec
from published import PublishedManifest


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", default="", help="a new agent release; carried over if omitted")
    parser.add_argument("--sha256", default="")
    parser.add_argument("--gitd-version", default="", help="the gitd this release ships; carried over if omitted")
    parser.add_argument("--gitd-sha256", default="")
    parser.add_argument("--platform-images", default="", help="platform.toml, to pin its images anew")
    parser.add_argument("--images-from", default="", help="the images of an earlier platform, to go back to")
    parser.add_argument("--image-notes", default="", help="docker-images' CHANGELOG.md, for the notes of new builds")
    parser.add_argument("--changelog", default="", help="the agent's CHANGELOG.md; this repository's if omitted")
    parser.add_argument("--ring", default="", choices=["", *list(Ring)], help="move the platform to this ring")
    parser.add_argument("--rollout", type=int, default=100, help="share of everybody, in the `all` ring")
    parser.add_argument("--urgent", action="store_true", help="install without waiting for the window")
    parser.add_argument("--min-version", default=None, help="oldest agent still allowed; carried over if omitted")
    parser.add_argument("--internal", default="", help="comma-separated ids of the internal ring")
    parser.add_argument("--canary", default="", help="comma-separated ids of the canary ring")
    parser.add_argument("--halt", action="store_true", help="stop the platform where it is")
    parser.add_argument("--output", default="dist")
    return parser.parse_args()


def sign(arguments: argparse.Namespace) -> None:
    seed = os.environ.get("AGENT_SIGNING_KEY", "")
    if not seed:
        sys.exit("AGENT_SIGNING_KEY is not set")
    previous = PublishedManifest.read()
    manifest = ReleaseManifestWriter(arguments).build(previous)
    document = msgspec.json.format(msgspec.json.encode(manifest), indent=2)
    output = Path(arguments.output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "manifest.json").write_bytes(document)
    (output / "manifest.json.sig").write_text(ReleaseSignature.sign(document, seed))
    ReleaseSignature.verify(document, (output / "manifest.json.sig").read_text())
    (output / "notes.md").write_text(PublishedManifest.notes(previous, manifest))
    print(document.decode())


if __name__ == "__main__":
    sign(arguments())
