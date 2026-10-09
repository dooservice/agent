"""The images of `platform.toml`, each tag resolved to the digest it has right now.

Asked of the registry the way Docker asks it: anonymously, with the token the registry's
own challenge names. A tag that is not there stops the platform from being signed, which
is the point — a server should never be told to run an image nobody can pull.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys
import tomllib

from dooservice_transport.releases import PinnedImage, PlatformImages
import httpx

DOCKER_HUB = "registry-1.docker.io"
MANIFEST_TYPES = ", ".join((
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
))
CHALLENGE = re.compile(r'(\w+)="([^"]*)"')
DATED_TAGS_TRIED = 5
OUR_IMAGES = "ghcr.io/dooservice/"


class RegistryDigests:
    def __init__(self, client: httpx.Client) -> None:
        self.client = client

    @staticmethod
    def split(label: str) -> tuple[str, str, str]:
        """Registry, repository and tag, Docker Hub's official images included."""
        name, _, tag = label.rpartition(":")
        first, _, rest = name.partition("/")
        if "." not in first or not rest:
            return DOCKER_HUB, name if "/" in name else f"library/{name}", tag
        return first, rest, tag

    def get(self, url: str, method: str = "HEAD") -> httpx.Response:
        """A request to the registry, with the anonymous token its challenge names when it asks."""
        answer = self.client.request(method, url, headers={"Accept": MANIFEST_TYPES})
        if answer.status_code != httpx.codes.UNAUTHORIZED:
            return answer
        challenge = dict(CHALLENGE.findall(answer.headers.get("www-authenticate", "")))
        asked = {"service": challenge.get("service", ""), "scope": challenge.get("scope", "")}
        token = self.client.get(challenge["realm"], params=asked).json()["token"]
        return self.client.request(method, url, headers={"Accept": MANIFEST_TYPES, "Authorization": f"Bearer {token}"})

    def digest(self, label: str, stamp: str) -> PinnedImage:
        """The image under `label` now, with the tag servers will call it by.

        Ours by the dated tag it was built with, `18.0-20261015-1210`, or when it has none,
        its tag and the platform's date. Anybody else's by its own tag, `v3.7.14`.
        """
        registry, repository, tag = self.split(label)
        answer = self.get(f"https://{registry}/v2/{repository}/manifests/{tag}")
        if answer.status_code != httpx.codes.OK or "docker-content-digest" not in answer.headers:
            sys.exit(f"{label} is not in its registry ({answer.status_code}); the platform is not signed")
        digest = answer.headers["docker-content-digest"]
        published = label.rpartition(":")[0]
        if published.startswith(OUR_IMAGES):
            tag = self.dated_tag(registry, repository, tag, digest) or f"{tag}-{stamp}"
        return PinnedImage(repository=published, tag=tag, digest=digest)

    def dated_tag(self, registry: str, repository: str, tag: str, digest: str) -> str:
        """The newest `<tag>-yyyymmdd-hhmm` with this digest, or nothing when none has it."""
        listed = self.get(f"https://{registry}/v2/{repository}/tags/list?n=1000", method="GET")
        tags = (listed.json().get("tags") or []) if listed.status_code == httpx.codes.OK else []
        for name in sorted((name for name in tags if name.startswith(f"{tag}-")), reverse=True)[:DATED_TAGS_TRIED]:
            answer = self.get(f"https://{registry}/v2/{repository}/manifests/{name}")
            if answer.headers.get("docker-content-digest") == digest:
                return name
        return ""


class PlatformComposition:
    @staticmethod
    def resolve(path: Path, stamp: str) -> PlatformImages:
        listed = tomllib.loads(path.read_text())
        with httpx.Client(timeout=30, follow_redirects=True) as client:
            registry = RegistryDigests(client)
            return PlatformImages(**{
                section: {key: registry.digest(label, stamp) for key, label in listed.get(section, {}).items()}
                for section in ("infrastructure", "odoo", "operator")
            })

    @staticmethod
    def keep_names(resolved: PlatformImages, published: PlatformImages) -> PlatformImages:
        """An image the published platform already names by a date keeps that name, so the
        same bytes are not renamed on every server each time a platform is signed."""
        for section in ("infrastructure", "odoo", "operator"):
            before, pinned = getattr(published, section), getattr(resolved, section)
            for key, image in pinned.items():
                if key in before and before[key].digest == image.digest and before[key].tag.count("-") >= 2:
                    pinned[key] = before[key]
        return resolved
