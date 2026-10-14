"""Take the published platform one ring further, or stop it, every hour.

    uv run python scripts/rollout.py

canary → early → stable. A ring is left once the platform has spent its hours there and
the orchestrator says the servers it reached are well: none put a step back, few went
silent, and their jobs fail no more than usual. When they are not, the platform is halted
where it is — the workflow fails, which is the mail — and goes further only by
`make promote`.

Writes a new manifest to `--output` only when it changes something; the workflow
publishes it when it is there.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

from dooservice_transport.releases import Ring
import httpx
from published import PublishedManifest
from release_rings import PLATFORM_FILE, RingPlan
from sign_release import ReleaseSigning

SILENT_SHARE = 0.05
FAILURE_GROWTH = 2.0
FAILURES_WORTH_A_LOOK = 5


class RolloutHealth:
    """What the orchestrator says of the servers this platform has reached."""

    def __init__(self, platform: str) -> None:
        url = os.environ["ORCHESTRATOR_URL"].rstrip("/")
        answer = httpx.get(
            f"{url}/platform/rollout/{platform}",
            headers={"Authorization": f"Bearer {os.environ['ROLLOUT_TOKEN']}"},
            timeout=30,
        )
        answer.raise_for_status()
        self.figures = answer.json()

    def problem(self) -> str:
        """Why the platform should stop, or nothing when it may go on."""
        figures = self.figures
        if figures["failed"]:
            return f"{', '.join(figures['failed'])} put a step back"
        if figures["silent"] > max(1, figures["reached"] * SILENT_SHARE):
            return f"{figures['silent']} of {figures['reached']} servers went silent"
        grew = figures["job_failure_ratio"] > figures["baseline_failure_ratio"] * FAILURE_GROWTH
        if grew and figures["job_failures"] >= FAILURES_WORTH_A_LOOK:
            return f"jobs fail at {figures['job_failure_ratio']:.0%} against {figures['baseline_failure_ratio']:.0%}"
        return ""


class RolloutAdvance:
    """Moving the published platform to its next ring, or halting it."""

    @staticmethod
    def advance(arguments: argparse.Namespace) -> None:
        current = PublishedManifest.read()
        if current is None or current.halted or current.ring is Ring.ALL:
            print("Nothing to do: no platform, halted, or stable already")
            return
        plan = RingPlan.of(Path(arguments.rings))
        here, there = RingPlan.label(current.ring), RingPlan.label(RingPlan.after(current.ring))
        empty = plan.nobody_in(current.ring)
        if not empty and RingPlan.hours_in(current) < current.ring.minimum_hours:
            print(f"{current.platform} stays in {here}: its hours there are not up")
            return
        configured = os.environ.get("ORCHESTRATOR_URL") and os.environ.get("ROLLOUT_TOKEN")
        if not empty and not configured:
            print(f"{current.platform} stays in {here}: there is no orchestrator to ask how its servers are")
            return
        problem = "" if empty else RolloutHealth(current.platform).problem()
        if problem:
            ReleaseSigning.sign(RolloutAdvance.signing(arguments, halt=True))
            sys.exit(f"{current.platform} halted in {here}: {problem}")
        ReleaseSigning.sign(RolloutAdvance.signing(arguments, ring=there))
        print(f"{current.platform} goes from {here} to {there}")

    @staticmethod
    def signing(arguments: argparse.Namespace, ring: str = "", halt: bool = False) -> argparse.Namespace:
        return argparse.Namespace(
            version="",
            sha256="",
            gitd_version="",
            gitd_sha256="",
            platform_images="",
            images_from="",
            image_notes="",
            changelog="",
            ring=ring,
            security=False,
            rings=arguments.rings,
            halt=halt,
            output=arguments.output,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rings", default=str(PLATFORM_FILE))
    parser.add_argument("--output", default="dist/release")
    RolloutAdvance.advance(parser.parse_args())
