"""Who a ring reaches, and how long a platform stays in it before going further.

`internal` and `canary` are servers named by id, in the repository variables
AGENT_INTERNAL and AGENT_CANARY. `early` adds the servers whose owners asked to go first,
which the orchestrator knows and the manifest only switches on. `all` is everybody, by
the share in `rollout_percent`. Agents older than rings follow the names and the share.
"""

from __future__ import annotations

from datetime import UTC, datetime

from dooservice_transport.releases import ReleaseManifest, Ring

MINIMUM_HOURS = {Ring.INTERNAL: 2, Ring.CANARY: 24, Ring.EARLY: 48, Ring.ALL: 0}


class RingPlan:
    def __init__(self, internal: str, canary: str) -> None:
        self.internal = self.names(internal)
        self.canary = self.names(canary)

    @staticmethod
    def names(listed: str) -> list[str]:
        return [name.strip() for name in listed.split(",") if name.strip()]

    def members(self, ring: Ring) -> list[str]:
        named = list(self.internal)
        if ring.includes(Ring.CANARY):
            named += [name for name in self.canary if name not in named]
        return named

    def nobody_in(self, ring: Ring) -> bool:
        """A ring with no server of its own to wait for: internal or canary with no names."""
        own = {Ring.INTERNAL: self.internal, Ring.CANARY: self.canary}
        return ring in own and not own[ring]

    def place(self, manifest: ReleaseManifest, ring: Ring, percent: int) -> None:
        manifest.ring = ring
        manifest.canary = self.members(ring)
        manifest.early = ring.includes(Ring.EARLY)
        manifest.rollout_percent = max(0, min(100, percent)) if ring == Ring.ALL else 0

    @staticmethod
    def hours_in(manifest: ReleaseManifest) -> float:
        if not manifest.ring_since:
            return float("inf")
        since = datetime.fromisoformat(manifest.ring_since)
        return (datetime.now(UTC) - since).total_seconds() / 3600
