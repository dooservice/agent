"""Take the published platform one ring further, or stop it, every hour.

    uv run python scripts/rollout.py --internal <ids> --canary <ids>

A ring is left once the platform has spent its hours there and the orchestrator says the
servers it reached are well: none put a step back, few went silent, and their jobs fail
no more than usual. When they are not, the platform is halted where it is — the workflow
fails, which is the mail — and goes further only by `make promote`.

Writes a new manifest to `--output` only when it changes something; the workflow
publishes it when it is there.
"""

from __future__ import annotations

import argparse
import os
import sys

from dooservice_transport.releases import Ring
import httpx
from published import PublishedManifest
from release_rings import RingPlan
from sign_release import sign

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


def advance(arguments: argparse.Namespace) -> None:
    current = PublishedManifest.read()
    if current is None or current.halted or (current.ring == Ring.ALL and current.rollout_percent >= 100):
        print("Nothing to do: no platform, halted, or everywhere already")
        return
    plan = RingPlan(arguments.internal, arguments.canary)
    waited = RingPlan.hours_in(current) >= current.ring.minimum_hours
    if not waited and not plan.nobody_in(current.ring):
        print(f"{current.platform} stays in {current.ring}: its hours there are not up")
        return
    configured = os.environ.get("ORCHESTRATOR_URL") and os.environ.get("ROLLOUT_TOKEN")
    if not plan.nobody_in(current.ring) and not configured:
        print(f"{current.platform} stays in {current.ring}: there is no orchestrator to ask how its servers are")
        return
    problem = RolloutHealth(current.platform).problem() if not plan.nobody_in(current.ring) else ""
    if problem:
        sign(signing(arguments, halt=True))
        sys.exit(f"{current.platform} halted in {current.ring}: {problem}")
    sign(signing(arguments, ring=current.ring.next()))
    print(f"{current.platform} goes from {current.ring} to {current.ring.next()}")


def signing(arguments: argparse.Namespace, ring: str = "", halt: bool = False) -> argparse.Namespace:
    return argparse.Namespace(
        version="", sha256="", gitd_version="", gitd_sha256="", platform_images="", images_from="",
        image_notes="", changelog="",
        ring=str(ring), rollout=100, urgent=False, min_version=None, internal=arguments.internal,
        canary=arguments.canary, halt=halt, output=arguments.output,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--internal", default="")
    parser.add_argument("--canary", default="")
    parser.add_argument("--output", default="dist/release")
    advance(parser.parse_args())
