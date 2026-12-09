"""When this server takes a new agent release, and why.

The hours come from the panel, through the schedule the agent keeps: off, it installs only
what the platform makes mandatory and what somebody asks for; on, it installs once the
rollout reaches it and the agent may restart — any hour without a window of its own, and
an urgent release without waiting for one. A server outside the platform's fleet, installed
on its own, takes a release only once the rollout reaches everybody, even when asked to.
"""

from __future__ import annotations

from datetime import datetime

from dooservice_transport.protocol.update_schedule import UpdateSchedule
from dooservice_transport.releases import AgentVersion, ReleaseManifest
import msgspec

from dooservice_sdk.platform.schedule import UpdateClock

from .reports import FailedRelease


class UpdateDecision(msgspec.Struct, frozen=True):
    install: bool
    reason: str


class UpdateRules(msgspec.Struct, frozen=True):
    agent_id: str
    current_version: str
    schedule: UpdateSchedule
    early: bool = False
    orchestrator: str = ""

    def decide(self, release: ReleaseManifest, requested: bool, now: datetime | None = None) -> UpdateDecision:
        target = release.version
        if not AgentVersion.older(self.current_version, target):
            return UpdateDecision(install=False, reason=f"already on {self.current_version}")
        if AgentVersion.older(self.current_version, release.min_version):
            minimum = release.min_version
            return UpdateDecision(install=True, reason=f"{self.current_version} is below the minimum {minimum}")
        reached = release.reaches(self.agent_id, self.early, self.orchestrator)
        if requested and (reached or release.in_fleet(self.orchestrator)):
            return UpdateDecision(install=True, reason="asked for from the panel")
        if FailedRelease.read() == target:
            return UpdateDecision(install=False, reason=f"{target} was rolled back here before")
        if not self.schedule.automatic:
            return UpdateDecision(install=False, reason="automatic updates are off")
        if not reached:
            return UpdateDecision(install=False, reason=f"the rollout of {target} has not reached this server")
        if release.urgent:
            return UpdateDecision(install=True, reason=f"{target} is urgent")
        if not UpdateClock(self.schedule).agent_may_restart(now):
            return UpdateDecision(install=False, reason="outside the agent's update window")
        return UpdateDecision(install=True, reason="the agent may restart now")
