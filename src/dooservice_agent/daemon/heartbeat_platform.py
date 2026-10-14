"""The platform as the heartbeat reports it: the last round, with the agent and gitd as this
process and the updater see them, and the hours and early setting it applies."""

from __future__ import annotations

from importlib.metadata import version

from dooservice_transport.protocol.server_state import ComponentState, ConvergenceState, GitdState, PlatformState
from dooservice_transport.protocol.update_schedule import UpdateSchedule
from dooservice_transport.releases import AgentVersion
import msgspec

from dooservice_sdk.platform.schedule import UpdateClock

from ..updates import FailedRelease, UpdaterState

AGENT_VERSION = version("dooservice-agent")


class HeartbeatPlatform:
    @staticmethod
    def of(report: PlatformState, gitd: GitdState, early: bool, schedule: UpdateSchedule) -> PlatformState:
        """Everything else goes as the round left it: a field added to the report reaches the
        heartbeat without being copied here by hand."""
        updater = UpdaterState.read()
        failed_agent = bool(FailedRelease.read()) and AgentVersion.older(AGENT_VERSION, FailedRelease.read())
        components = dict(report.components)
        components["agent"] = ComponentState(running=AGENT_VERSION, healthy=not failed_agent)
        components["gitd"] = ComponentState(
            running=gitd.version,
            healthy=bool(gitd.version) or not gitd.installed,
        )
        failed_step = report.failed_step or ("agent" if failed_agent else "") or updater.failed_step
        return msgspec.structs.replace(
            report,
            state=ConvergenceState.FAILED if failed_step else report.state,
            failed_step=failed_step,
            blocked_by=report.blocked_by or updater.blocked_by,
            components=components,
            early=early,
            schedule=schedule,
            system_timezone=UpdateClock.system_timezone(),
        )
