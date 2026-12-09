"""What is new for the customer, written per release and signed into the manifest.

The agent keeps them in RELEASE_NOTES.md, a section per version with a line per change and
language: `- es: …` and `- en: …`; the images keep theirs the same way, in docker-images'
RELEASE_NOTES.md. A changelog with a `### Novedades` section is still read. That is what
the panel shows; the changelogs stay technical. A new agent release, or a platform with a
new build of the images, cannot be signed without them.

Which notes a manifest signs is `manifest_notes`.
"""

from __future__ import annotations

from pathlib import Path
import re
import sys

from dooservice_transport.releases import NoteKind, ReleaseNote

AGENT_RELEASE_NOTES = Path(__file__).resolve().parent.parent / "RELEASE_NOTES.md"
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
            lines = cls.lines(text[section.end() : end])
            if not lines:
                break
            date = section.group("date") or ""
            return ReleaseNote(kind=kind, version=version, date=date, platform=platform, lines=lines)
        raise SystemExit(f"{changelog.name} has no notes for {version}: a line per change and language")

    @staticmethod
    def lines(section: str) -> dict[str, list[str]]:
        """The notes of a section by language, each line with its wrapped continuation: the
        whole section in RELEASE_NOTES.md, its `### Novedades` in a changelog."""
        found = NOTES.search(section)
        if found is not None:
            body = re.split(r"^### ", section[found.end() :], maxsplit=1, flags=re.MULTILINE)[0]
        elif "### " in section:
            return {}
        else:
            body = section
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
        """The build an image tag names: `20261009-3` from `18.0-20261009-3`, `16-20261009-3`
        or `20261009-3` itself."""
        first = tag.split("-", 1)[0]
        if len(first) == 8 and first.isdigit():
            return tag
        return tag.split("-", 1)[1] if "-" in tag else ""


if __name__ == "__main__":
    ReleaseNotes.of(NoteKind.AGENT, sys.argv[1], "", AGENT_RELEASE_NOTES)
