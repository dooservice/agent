"""The manifest a release, a platform or a promotion signs, built from the published one."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
from pathlib import Path

from dooservice_transport.releases import AgentBinary, PinnedImage, PlatformImages, ReleaseManifest, Ring
import httpx
from manifest_writer import ReleaseManifestWriter
import msgspec
from platform_images import PlatformComposition, RegistryDigests
from published import PublishedManifest
from release_rings import MINIMUM_HOURS, RingPlan

BINARY = AgentBinary(path="agent/1.87.2/dooservice-agent", sha256="a" * 64)
IMAGES = PlatformImages(odoo={"18.0": PinnedImage(repository="odoo", tag="18.0", digest="sha256:" + "b" * 64)})


def published(**fields: object) -> ReleaseManifest:
    defaults: dict[str, object] = {
        "version": "1.87.2", "binaries": {"linux-amd64": BINARY}, "platform": "2026.10.01.0300", "images": IMAGES,
        "ring": Ring.CANARY, "ring_since": "2026-10-01T03:00:00+00:00", "canary": ["agent-1"],
    }
    return ReleaseManifest(**{**defaults, **fields})


def given(**fields: object) -> argparse.Namespace:
    defaults: dict[str, object] = {
        "version": "", "sha256": "", "gitd_version": "", "gitd_sha256": "", "platform_images": "", "images_from": "",
        "ring": "",
        "rollout": 100, "urgent": False, "min_version": None, "internal": "lab-1", "canary": "agent-1,agent-2",
        "halt": False, "output": "dist",
    }
    return argparse.Namespace(**{**defaults, **fields})


def test_a_new_agent_is_a_new_platform_that_starts_inside() -> None:
    manifest = ReleaseManifestWriter(given(version="1.88.0", sha256="c" * 64)).build(published())
    assert manifest.platform != "2026.10.01.0300"
    assert manifest.ring is Ring.INTERNAL
    assert manifest.canary == ["lab-1"]
    assert manifest.rollout_percent == 0
    assert manifest.images == IMAGES


def test_moving_a_ring_keeps_the_platform_and_its_images() -> None:
    manifest = ReleaseManifestWriter(given(ring="early")).build(published())
    assert manifest.platform == "2026.10.01.0300"
    assert manifest.binaries["linux-amd64"] == BINARY
    assert manifest.canary == ["lab-1", "agent-1", "agent-2"]
    assert manifest.early
    assert manifest.ring_since != "2026-10-01T03:00:00+00:00"


def test_everybody_is_the_share_and_everything_before_it() -> None:
    manifest = ReleaseManifestWriter(given(ring="all", rollout=100)).build(published())
    assert manifest.rollout_percent == 100
    assert manifest.early


def test_a_halt_stays_until_the_platform_is_moved_on_purpose() -> None:
    halted = ReleaseManifestWriter(given(halt=True)).build(published())
    assert halted.halted
    assert halted.ring is Ring.CANARY
    assert ReleaseManifestWriter(given()).build(halted).halted
    assert not ReleaseManifestWriter(given(ring="early")).build(halted).halted


def test_a_ring_with_nobody_named_in_it_is_not_waited_for() -> None:
    assert RingPlan("", "agent-1").nobody_in(Ring.INTERNAL)
    assert not RingPlan("", "agent-1").nobody_in(Ring.CANARY)
    assert not RingPlan("", "").nobody_in(Ring.EARLY)


def test_the_hours_in_a_ring_count_from_when_it_got_there() -> None:
    since = (datetime.now(UTC) - timedelta(hours=MINIMUM_HOURS[Ring.CANARY] + 1)).isoformat()
    assert RingPlan.hours_in(published(ring_since=since)) > MINIMUM_HOURS[Ring.CANARY]


def registry(tags: dict[str, str]) -> RegistryDigests:
    """A registry where each tag has a digest, answering without a token."""

    def answer(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/tags/list"):
            return httpx.Response(200, json={"tags": list(tags)})
        tag = request.url.path.rpartition("/")[2]
        return httpx.Response(200, headers={"docker-content-digest": tags[tag]})

    return RegistryDigests(httpx.Client(transport=httpx.MockTransport(answer)))


def test_an_image_is_pinned_under_the_dated_tag_it_was_built_with() -> None:
    tags = {"18.0": "sha256:new", "18.0-20261015-1210": "sha256:new", "18.0-20261009-0450": "sha256:old"}
    image = registry(tags).digest("ghcr.io/dooservice/dooservice-odoo:18.0", "20261020-0900")
    assert image.tag == "18.0-20261015-1210"
    assert image.digest == "sha256:new"


def test_an_image_built_before_dated_tags_takes_the_platform_date() -> None:
    image = registry({"18.0": "sha256:new"}).digest("ghcr.io/dooservice/dooservice-odoo:18.0", "20261020-0900")
    assert image.tag == "18.0-20261020-0900"


def test_anybody_elses_image_keeps_its_own_tag() -> None:
    assert registry({"v3.7.14": "sha256:t"}).digest("traefik:v3.7.14", "20261020-0900").tag == "v3.7.14"


def test_the_same_image_keeps_its_name_on_the_next_platform() -> None:
    named = PinnedImage(repository="ghcr.io/dooservice/dooservice-odoo", tag="18.0-20261009-0450", digest="sha256:a")
    renamed = PinnedImage(repository="ghcr.io/dooservice/dooservice-odoo", tag="18.0-20261020-0900", digest="sha256:a")
    kept = PlatformComposition.keep_names(PlatformImages(odoo={"18.0": renamed}), PlatformImages(odoo={"18.0": named}))
    assert kept.odoo["18.0"].tag == "18.0-20261009-0450"


def test_an_agent_release_keeps_the_published_images() -> None:
    manifest = ReleaseManifestWriter(given(version="1.94.0", sha256="c" * 64)).build(published())
    assert manifest.platform != "2026.10.01.0300"
    assert manifest.images == IMAGES


def test_going_back_takes_the_images_of_an_earlier_platform(tmp_path: Path) -> None:
    earlier = PlatformImages(odoo={"18.0": PinnedImage(repository="odoo", tag="18.0-20261002", digest="sha256:e")})
    images_file = tmp_path / "images.json"
    images_file.write_bytes(msgspec.json.encode(earlier))
    manifest = ReleaseManifestWriter(given(images_from=str(images_file), ring="canary")).build(published())
    assert manifest.images == earlier
    assert manifest.version == "1.87.2"
    assert manifest.ring is Ring.CANARY


def test_a_revision_is_told_by_its_date() -> None:
    for tag in ("18.0-20261010", "16-20261010-2", "18.0-20261009-0718"):
        assert PlatformComposition.dated(tag)
    for tag in ("18.0", "v3.7.14", "v0.1.34", "16"):
        assert not PlatformComposition.dated(tag)


def test_the_notes_say_what_changed_and_what_did_not() -> None:
    newer = PinnedImage(repository="odoo", tag="18.0-20261010", digest="sha256:n")
    notes = PublishedManifest.notes(published(), published(images=PlatformImages(odoo={"18.0": newer})))
    assert "`18.0` → **`18.0-20261010`**" in notes
    assert "unchanged" not in notes
    assert "unchanged" in PublishedManifest.notes(published(), published())
