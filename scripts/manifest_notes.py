"""Which notes a manifest signs: those of a new agent release and of each new build of the
images, on top of the ones it carries over.

Each manifest carries the notes of the one before it and puts its own first, so a server
that skips releases still finds what each of them brought. What it carries is read again
from the changelogs each time, so a text corrected there is what the next signing shows.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from dooservice_transport.releases import NoteKind, PlatformImages, ReleaseManifest, ReleaseNote
from release_notes import AGENT_RELEASE_NOTES, ReleaseNotes


class ManifestNotes:
    @classmethod
    def for_manifest(
        cls,
        arguments: argparse.Namespace,
        previous: ReleaseManifest | None,
        version: str,
        images: PlatformImages,
        platform: str,
    ) -> list[ReleaseNote]:
        """The notes a manifest carries: those of a new agent release and of each new build of
        the images, on top of the ones before."""
        new = []
        if arguments.sha256 and (previous is None or version != previous.version):
            notes = Path(arguments.changelog or AGENT_RELEASE_NOTES)
            new.append(ReleaseNotes.of(NoteKind.AGENT, version, platform, notes))
        if arguments.platform_images:
            known = cls.revisions(previous.images) if previous else set()
            for revision in sorted(cls.revisions(images) - known, reverse=True):
                new.append(ReleaseNotes.of(NoteKind.IMAGES, revision, platform, Path(arguments.image_notes)))
        carried = [cls.reread(note, arguments) for note in previous.notes] if previous else []
        return ReleaseNotes.merged(new, carried)

    @classmethod
    def reread(cls, note: ReleaseNote, arguments: argparse.Namespace) -> ReleaseNote:
        """A note carried over, in the words its changelog has now: a correction to the text
        reaches the panel at the next signing, a promotion included."""
        agent = note.kind == NoteKind.AGENT
        source = Path(arguments.changelog or AGENT_RELEASE_NOTES) if agent else Path(arguments.image_notes or "")
        if not source.is_file():
            return note
        try:
            return ReleaseNotes.of(note.kind, note.version, note.platform, source)
        except SystemExit:
            return note

    @classmethod
    def revisions(cls, images: PlatformImages) -> set[str]:
        pinned = [*images.infrastructure.values(), *images.odoo.values(), *images.operator.values()]
        revisions = {ReleaseNotes.revision_of(image.tag) for image in pinned}
        return {revision for revision in revisions if revision[:8].isdigit()}
