"""What is new for the customer, written in each changelog and signed into the manifest.

A version's section of the changelog — the agent's, or the images' in docker-images — has a
`### Novedades` with a line per change and language: `- es: …` and `- en: …`. That is what
the panel shows, and the rest of the changelog stays technical. A new agent release, or a
platform with a new build of the images, cannot be signed without them, as it cannot
without the section itself.

Each manifest carries the notes of the one before it and puts its own first, so a server
that skips releases still finds what each of them brought.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

from dooservice_transport.releases import NoteKind, PlatformImages, ReleaseManifest, ReleaseNote

AGENT_CHANGELOG = Path(__file__).resolve().parent.parent / "CHANGELOG.md"
CARRIED_NOTES = 20
SECTION = re.compile(r"^## \[(?P<version>[^\]]+)\](?:\s+—\s+(?P<date>\S+))?", re.MULTILINE)
NOTES = re.compile(r"^### Novedades\s*$", re.MULTILINE)
LINE = re.compile(r"^- (?P<language>[a-z]{2}): (?P<text>.+)$")


class ReleaseNotes:
    @classmethod
    def of(cls, kind: NoteKind, version: str, platform: str, changelog: Path) -> ReleaseNote:
        """The notes of `version`; it is an error for them to be missing."""
        text = changelog.read_text() if changelog.exists() else ""
        sections = list(SECTION.finditer(text))
        for index, section in enumerate(sections):
            if section.group("version") != version:
                continue
            end = sections[index + 1].start() if index + 1 < len(sections) else len(text)
            lines = cls.lines(text[section.end():end])
            if not lines:
                break
            date = section.group("date") or ""
            return ReleaseNote(kind=kind, version=version, date=date, platform=platform, lines=lines)
        raise SystemExit(f"{changelog.name} has no ### Novedades for {version}: write them for the customer, es and en")

    @staticmethod
    def lines(section: str) -> dict[str, list[str]]:
        """The `### Novedades` of a section, by language, each line with its wrapped continuation."""
        found = NOTES.search(section)
        if found is None:
            return {}
        body = re.split(r"^### ", section[found.end():], maxsplit=1, flags=re.MULTILINE)[0]
        lines: dict[str, list[str]] = {}
        last: tuple[str, int] | None = None
        for raw in body.splitlines():
            line = LINE.match(raw.strip()) if raw.startswith("- ") else None
            if line is not None:
                language = line.group("language")
                lines.setdefault(language, []).append(line.group("text").strip())
                last = (language, len(lines[language]) - 1)
            elif raw.startswith("  ") and raw.strip() and last is not None:
                language, position = last
                lines[language][position] = f"{lines[language][position]} {raw.strip()}"
        return lines

    @staticmethod
    def merged(new: list[ReleaseNote], previous: list[ReleaseNote]) -> list[ReleaseNote]:
        """The new notes first, then the ones carried over that they do not replace."""
        named = {(note.kind, note.version) for note in new}
        kept = [note for note in previous if (note.kind, note.version) not in named]
        return [*new, *kept][:CARRIED_NOTES]

    @staticmethod
    def revision_of(tag: str) -> str:
        """The build an image tag names: `20261009-3` from `18.0-20261009-3` or `16-20261009-3`."""
        return tag.split("-", 1)[1] if "-" in tag else ""

    @classmethod
    def for_manifest(
        cls, arguments: argparse.Namespace, previous: ReleaseManifest | None, version: str, images: PlatformImages,
        platform: str,
    ) -> list[ReleaseNote]:
        """The notes a manifest carries: those of a new agent release and of each new build of
        the images, on top of the ones before."""
        new = []
        if arguments.sha256 and (previous is None or version != previous.version):
            new.append(cls.of(NoteKind.AGENT, version, platform, Path(arguments.changelog or AGENT_CHANGELOG)))
        if arguments.platform_images:
            known = cls.revisions(previous.images) if previous else set()
            for revision in sorted(cls.revisions(images) - known, reverse=True):
                new.append(cls.of(NoteKind.IMAGES, revision, platform, Path(arguments.image_notes)))
        return cls.merged(new, previous.notes if previous else [])

    @classmethod
    def revisions(cls, images: PlatformImages) -> set[str]:
        pinned = [*images.infrastructure.values(), *images.odoo.values(), *images.operator.values()]
        return {revision for image in pinned if (revision := cls.revision_of(image.tag)) and revision[:8].isdigit()}


if __name__ == "__main__":
    ReleaseNotes.of(NoteKind.AGENT, sys.argv[1], "", AGENT_CHANGELOG)
