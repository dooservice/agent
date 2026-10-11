"""Who a ring reaches, and how long a platform stays in it before going further.

Three rings: `canary`, our own servers with real customers, named in `platform.toml`;
`early`, the servers whose owners asked to go first, which the orchestrator knows and the
manifest only switches on; and `stable`, everybody. `stable` is written `all` in the
manifest, and the ring `internal` stays readable there, because servers already installed
read those words: a platform left in `internal` simply moves on to `canary`.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
import tomllib

from dooservice_transport.releases import ReleaseManifest, Ring

PLATFORM_FILE = Path(__file__).resolve().parent.parent / "platform.toml"
RING_NAMES = {"canary": Ring.CANARY, "early": Ring.EARLY, "stable": Ring.ALL}


class RingPlan:
    def __init__(self, canary: list[str]) -> None:
        self.canary = [name.strip() for name in canary if name.strip()]

    @classmethod
    def of(cls, path: Path = PLATFORM_FILE) -> RingPlan:
        return cls(tomllib.loads(path.read_text()).get("rings", {}).get("canary", []))

    @staticmethod
    def named(name: str) -> Ring:
        """The ring a person calls `canary`, `early` or `stable`."""
        return RING_NAMES[name]

    @staticmethod
    def label(ring: Ring) -> str:
        return next((name for name, named in RING_NAMES.items() if named is ring), str(ring))

    @staticmethod
    def after(ring: Ring) -> Ring:
        return Ring.CANARY if ring is Ring.INTERNAL else ring.next()

    def members(self, ring: Ring) -> list[str]:
        return list(self.canary) if ring.includes(Ring.CANARY) else []

    def nobody_in(self, ring: Ring) -> bool:
        """A ring with no server of its own to wait for: the old `internal`, or canary with no names."""
        return ring is Ring.INTERNAL or (ring is Ring.CANARY and not self.canary)

    def place(self, manifest: ReleaseManifest, ring: Ring) -> None:
        manifest.ring = ring
        manifest.canary = self.members(ring)
        manifest.internal_servers = list(self.canary)
        manifest.early = ring.includes(Ring.EARLY)
        manifest.rollout_percent = 100 if ring is Ring.ALL else 0

    @staticmethod
    def hours_in(manifest: ReleaseManifest) -> float:
        if not manifest.ring_since:
            return float("inf")
        since = datetime.fromisoformat(manifest.ring_since)
        return (datetime.now(UTC) - since).total_seconds() / 3600
