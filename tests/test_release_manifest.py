"""The manifest a release, a platform or a promotion signs, built from the published one."""

from __future__ import annotations

import argparse
from datetime import UTC, datetime, timedelta
from pathlib import Path

from dooservice_transport.releases import AgentBinary, NoteKind, PinnedImage, PlatformImages, ReleaseManifest, Ring
import httpx
from manifest_notes import ManifestNotes
from manifest_writer import PlatformName, ReleaseManifestWriter
import msgspec
from platform_images import PlatformComposition, RegistryDigests
from published import PublishedManifest
import pytest
from release_notes import ReleaseNotes
from release_rings import RingPlan

NOTED = Path(__file__).parent / "fixtures" / "CHANGELOG.md"
BINARY = AgentBinary(path="agent/1.87.2/dooservice-agent", sha256="a" * 64)
IMAGES = PlatformImages(odoo={"18.0": PinnedImage(repository="odoo", tag="18.0", digest="sha256:" + "b" * 64)})


def published(**fields: object) -> ReleaseManifest:
    defaults: dict[str, object] = {
        "version": "1.87.2",
        "binaries": {"linux-amd64": BINARY},
        "platform": "2026.10.01.0300",
        "images": IMAGES,
        "ring": Ring.CANARY,
        "ring_since": "2026-10-01T03:00:00+00:00",
        "canary": ["agent-1"],
    }
    return ReleaseManifest(**{**defaults, **fields})


def given(**fields: object) -> argparse.Namespace:
    defaults: dict[str, object] = {
        "version": "",
        "sha256": "",
        "gitd_version": "",
        "gitd_sha256": "",
        "platform_images": "",
        "images_from": "",
        "ring": "",
        "image_notes": "",
        "changelog": str(NOTED),
        "security": False,
        "halt": False,
        "output": "dist",
    }
    return argparse.Namespace(**{**defaults, **fields})


def writer(**fields: object) -> ReleaseManifestWriter:
    return ReleaseManifestWriter(given(**fields), RingPlan(["agent-1", "agent-2"]))


def test_a_new_agent_is_a_new_platform_that_starts_in_canary() -> None:
    manifest = writer(version="1.88.0", sha256="c" * 64).build(published())
    assert manifest.platform != "2026.10.01.0300"
    assert manifest.ring is Ring.CANARY
    assert manifest.canary == ["agent-1", "agent-2"]
    assert manifest.rollout_percent == 0
    assert not manifest.early
    assert manifest.images == IMAGES


def test_a_platform_is_named_by_its_month_and_how_many_came_before() -> None:
    october = datetime(2026, 10, 20, tzinfo=UTC)
    assert PlatformName.after(published(platform="2026.10.09.0737"), october) == "2026.10.1"
    assert PlatformName.after(published(platform="2026.10.4"), october) == "2026.10.5"
    assert PlatformName.after(published(platform="2026.09.7"), october) == "2026.10.1"
    assert PlatformName.after(None, october) == "2026.10.1"


def test_a_platform_keeps_when_it_was_made_from_ring_to_ring() -> None:
    made = writer(version="1.88.0", sha256="c" * 64).build(published())
    assert made.platform_at
    assert writer(ring="early").build(made).platform_at == made.platform_at
    assert writer(ring="early").build(published()).platform_at == ""


def test_moving_a_ring_keeps_the_platform_and_its_images() -> None:
    manifest = writer(ring="early").build(published())
    assert manifest.platform == "2026.10.01.0300"
    assert manifest.binaries["linux-amd64"] == BINARY
    assert manifest.canary == ["agent-1", "agent-2"]
    assert manifest.early
    assert manifest.ring_since != "2026-10-01T03:00:00+00:00"


def test_stable_is_everybody_and_everything_before_it() -> None:
    manifest = writer(ring="stable").build(published())
    assert manifest.ring is Ring.ALL
    assert manifest.rollout_percent == 100
    assert manifest.early


def test_a_security_fix_goes_to_everybody_now_and_nobody_stays_below_it() -> None:
    manifest = writer(security=True).build(published())
    assert (manifest.ring, manifest.urgent, manifest.min_version) == (Ring.ALL, True, "1.87.2")
    assert manifest.rollout_percent == 100
    assert not writer(ring="stable").build(manifest).urgent


def test_a_halt_stays_until_the_platform_is_moved_on_purpose() -> None:
    halted = writer(halt=True).build(published())
    assert halted.halted
    assert halted.ring is Ring.CANARY
    assert writer().build(halted).halted
    assert not writer(ring="early").build(halted).halted


def test_the_old_internal_ring_and_an_empty_canary_are_not_waited_for() -> None:
    assert RingPlan(["agent-1"]).nobody_in(Ring.INTERNAL)
    assert RingPlan.after(Ring.INTERNAL) is Ring.CANARY
    assert not RingPlan(["agent-1"]).nobody_in(Ring.CANARY)
    assert RingPlan([]).nobody_in(Ring.CANARY)
    assert not RingPlan([]).nobody_in(Ring.EARLY)


def test_the_canary_servers_come_from_the_platform_file(tmp_path: Path) -> None:
    listed = tmp_path / "platform.toml"
    listed.write_text('[rings]\ncanary = ["agent-1", " lab-2 "]\n')
    assert RingPlan.of(listed).canary == ["agent-1", "lab-2"]
    assert RingPlan.of().canary, "this repository's platform.toml names its canary servers"


def test_the_rings_are_called_canary_early_and_stable() -> None:
    assert [RingPlan.label(ring) for ring in (Ring.CANARY, Ring.EARLY, Ring.ALL)] == ["canary", "early", "stable"]


def test_the_hours_in_a_ring_count_from_when_it_got_there() -> None:
    since = (datetime.now(UTC) - timedelta(hours=Ring.CANARY.minimum_hours + 1)).isoformat()
    assert RingPlan.hours_in(published(ring_since=since)) > Ring.CANARY.minimum_hours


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
    manifest = writer(version="1.94.0", sha256="c" * 64).build(published())
    assert manifest.platform != "2026.10.01.0300"
    assert manifest.images == IMAGES


def test_going_back_takes_the_images_of_an_earlier_platform(tmp_path: Path) -> None:
    earlier = PlatformImages(odoo={"18.0": PinnedImage(repository="odoo", tag="18.0-20261002", digest="sha256:e")})
    images_file = tmp_path / "images.json"
    images_file.write_bytes(msgspec.json.encode(earlier))
    manifest = writer(images_from=str(images_file), ring="canary").build(published())
    assert manifest.images == earlier
    assert manifest.version == "1.87.2"
    assert manifest.ring is Ring.CANARY


def test_going_back_stays_in_the_ring_the_bad_images_reached(tmp_path: Path) -> None:
    images_file = tmp_path / "images.json"
    images_file.write_bytes(msgspec.json.encode(IMAGES))
    manifest = writer(images_from=str(images_file)).build(published(ring=Ring.EARLY))
    assert manifest.ring is Ring.EARLY
    assert manifest.platform != "2026.10.01.0300"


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


AGENT_NOTES = """# Changelog

## [1.98.0] — 2026-10-12

### Novedades
- es: Todavía no publicada.
- en: Not shipped yet.

## [1.94.0] — 2026-10-09

### Novedades
- es: Los horarios de actualización se ponen desde el panel.
- en: Update hours are set from the panel.
- es: El agente se actualiza en cuanto no tiene trabajos,
  sin cortar nada.

### Changed
- **Technical detail**, which the panel does not show.

## [1.88.0] — 2026-10-01

### Novedades
- es: Primera.
- en: First.

## [1.87.9] — 2026-09-30

### Changed
- No notes for the customer.
"""

IMAGE_NOTES = """# Changelog

## [20261009-3] — 2026-10-09

### Novedades
- es: Odoo instala requirements.txt desde /mnt/addons.
- en: Odoo installs requirements.txt from /mnt/addons.
"""


def test_the_notes_are_the_novedades_of_the_release(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(AGENT_NOTES)
    note = ReleaseNotes.of(NoteKind.AGENT, "1.94.0", "2026.10.09.2000", changelog)
    assert (note.version, note.date, note.platform) == ("1.94.0", "2026-10-09", "2026.10.09.2000")
    assert note.lines == {
        "es": [
            "Los horarios de actualización se ponen desde el panel.",
            "El agente se actualiza en cuanto no tiene trabajos, sin cortar nada.",
        ],
        "en": ["Update hours are set from the panel."],
    }


def test_a_release_without_novedades_is_not_signed(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(AGENT_NOTES)
    with pytest.raises(SystemExit, match="Novedades"):
        writer(version="1.87.9", sha256="c" * 64, changelog=str(changelog)).build(published())


def test_a_new_release_puts_its_notes_before_the_ones_carried_over(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(AGENT_NOTES)
    first = writer(version="1.88.0", sha256="c" * 64, changelog=str(changelog)).build(published())
    second = writer(version="1.94.0", sha256="d" * 64, changelog=str(changelog)).build(first)
    assert [note.version for note in second.notes] == ["1.94.0", "1.88.0"]
    promoted = writer(ring="canary", changelog=str(changelog)).build(second)
    assert promoted.notes == second.notes


def test_a_new_build_of_the_images_brings_its_notes(tmp_path: Path) -> None:
    notes = tmp_path / "IMAGES.md"
    notes.write_text(IMAGE_NOTES)
    image = PinnedImage(repository="odoo", tag="18.0-20261009-3", digest="sha256:" + "e" * 64)
    arguments = given(platform_images="platform.toml", image_notes=str(notes))
    rebuilt = PlatformImages(odoo={"18.0": image})
    found = ManifestNotes.for_manifest(arguments, published(), "1.87.2", rebuilt, "2026.10.09.2100")
    assert [(note.kind, note.version) for note in found] == [(NoteKind.IMAGES, "20261009-3")]


def test_a_corrected_text_reaches_the_next_signing(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(AGENT_NOTES)
    released = writer(version="1.94.0", sha256="d" * 64, changelog=str(changelog)).build(published())
    corrected = AGENT_NOTES.replace("Update hours are set from the panel.", "Update schedules are set in the panel.")
    changelog.write_text(corrected)
    promoted = writer(ring="canary", changelog=str(changelog)).build(released)
    assert promoted.notes[0].lines["en"] == ["Update schedules are set in the panel."]


def test_a_preview_version_needs_its_image(tmp_path: Path) -> None:
    listed = tmp_path / "platform.toml"
    listed.write_text('[odoo]\n"20.0" = "ghcr.io/dooservice/dooservice-odoo:20.0"\n\n[preview]\nodoo = ["21.0"]\n')
    with pytest.raises(SystemExit, match="21.0"):
        PlatformComposition.resolve(listed, "20261013")
