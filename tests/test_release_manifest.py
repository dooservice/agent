"""The manifest a release, a platform or a promotion signs, built from the published one."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta

from dooservice_transport.releases import AgentBinary, PinnedImage, PlatformImages, ReleaseManifest, Ring
from manifest_writer import ReleaseManifestWriter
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
        "version": "", "sha256": "", "gitd_version": "", "gitd_sha256": "", "platform_images": "", "ring": "",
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
