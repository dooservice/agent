"""Where the published platform is, for a person at a terminal.

    make status

Read from what servers read, checked against its signature: what it brings, which ring
it is in and since when, and when the hourly rollout may move it on.
"""

from __future__ import annotations

from dooservice_transport.releases import ReleaseManifest, Ring
from published import PublishedManifest
from release_rings import RingPlan


class PlatformStatus:
    @staticmethod
    def lines(manifest: ReleaseManifest, plan: RingPlan) -> list[str]:
        ring = RingPlan.label(manifest.ring)
        hours = RingPlan.hours_in(manifest)
        gitd = manifest.companions.get("gitd")
        lines = [
            f"Platform  {manifest.platform}",
            f"Agent     {manifest.version}" + (f" · gitd {gitd.path.split('/')[1]}" if gitd else ""),
            f"Ring      {ring}, {hours:.0f} h there" + (" · HALTED" if manifest.halted else ""),
        ]
        if manifest.urgent or manifest.min_version:
            lines.append(f"Security  urgent={manifest.urgent} · oldest allowed {manifest.min_version or 'any'}")
        if manifest.ring is not Ring.ALL and not manifest.halted:
            left = 0 if plan.nobody_in(manifest.ring) else max(0, manifest.ring.minimum_hours - hours)
            after = RingPlan.label(RingPlan.after(manifest.ring))
            lines.append(f"Next      {after} in about {left:.0f} h, at the hourly round, if its servers are well")
        return lines


if __name__ == "__main__":
    published = PublishedManifest.read()
    shown = PlatformStatus.lines(published, RingPlan.of()) if published else ["No trusted platform is published"]
    print("\n".join(shown))
