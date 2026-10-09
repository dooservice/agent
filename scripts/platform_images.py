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

    def digest(self, label: str) -> PinnedImage:
        registry, repository, tag = self.split(label)
        url = f"https://{registry}/v2/{repository}/manifests/{tag}"
        answer = self.client.head(url, headers={"Accept": MANIFEST_TYPES})
        if answer.status_code == httpx.codes.UNAUTHORIZED:
            challenge = dict(CHALLENGE.findall(answer.headers.get("www-authenticate", "")))
            asked = {"service": challenge.get("service", ""), "scope": challenge.get("scope", "")}
            token = self.client.get(challenge["realm"], params=asked).json()["token"]
            answer = self.client.head(url, headers={"Accept": MANIFEST_TYPES, "Authorization": f"Bearer {token}"})
        if answer.status_code != httpx.codes.OK or "docker-content-digest" not in answer.headers:
            sys.exit(f"{label} is not in its registry ({answer.status_code}); the platform is not signed")
        published = label.rpartition(":")[0]
        return PinnedImage(repository=published, tag=tag, digest=answer.headers["docker-content-digest"])


class PlatformComposition:
    @staticmethod
    def resolve(path: Path) -> PlatformImages:
        listed = tomllib.loads(path.read_text())
        with httpx.Client(timeout=30, follow_redirects=True) as client:
            registry = RegistryDigests(client)
            return PlatformImages(**{
                section: {key: registry.digest(label) for key, label in listed.get(section, {}).items()}
                for section in ("infrastructure", "odoo", "operator")
            })
