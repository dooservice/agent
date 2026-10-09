"""The platform servers read now, and what a new one changes against it."""

from __future__ import annotations

from dooservice_transport.errors import ReleaseSignatureError
from dooservice_transport.releases import (
    MANIFEST_PATH,
    SIGNATURE_PATH,
    PlatformImages,
    ReleaseManifest,
    ReleaseSignature,
)
import httpx

RELEASES_URL = "https://get.dooservice.sh"


class PublishedManifest:
    @staticmethod
    def read() -> ReleaseManifest | None:
        """The manifest being replaced, if there is a trusted one."""
        try:
            document = httpx.get(f"{RELEASES_URL}/{MANIFEST_PATH}", timeout=30)
            signature = httpx.get(f"{RELEASES_URL}/{SIGNATURE_PATH}", timeout=30)
            document.raise_for_status()
            signature.raise_for_status()
            return ReleaseSignature.verify(document.content, signature.text)
        except (httpx.HTTPError, ReleaseSignatureError):
            return None

    @staticmethod
    def notes(previous: ReleaseManifest | None, manifest: ReleaseManifest) -> str:
        """What the new platform brings, image by image, in Markdown for the run's summary."""
        before = previous.images if previous else PlatformImages()
        lines = [f"## Platform {manifest.platform} · agent {manifest.version} · ring {manifest.ring}", ""]
        for section in ("infrastructure", "odoo", "operator"):
            for key, image in getattr(manifest.images, section).items():
                old = getattr(before, section).get(key)
                if old is not None and old.digest == image.digest:
                    lines.append(f"- {section} {key}: `{image.tag}`, unchanged")
                else:
                    lines.append(f"- {section} {key}: `{old.tag if old else 'none'}` → **`{image.tag}`**")
        return "\n".join(lines) + "\n"
