"""The heartbeat announces what every agent of this version can do, with or without consoles.

The orchestrator sends a platform, an update hour, a restore test or a clone from a
backup only to a server that announced it; one missing here is a feature that quietly
stops on every server that takes this agent.
"""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from dooservice_agent.daemon.serve import HeartbeatSender
from dooservice_protocol import AgentCapability

ALWAYS = {
    AgentCapability.BACKUP_HISTORY,
    AgentCapability.BACKUP_VERIFY,
    AgentCapability.BACKUP_ORIGIN,
    AgentCapability.CLONE_FROM_BACKUP,
    AgentCapability.RESULTS,
    AgentCapability.PLATFORM,
    AgentCapability.SCHEDULE,
    AgentCapability.TAKE_NOW,
    AgentCapability.BRAIN_ASK,
    AgentCapability.ASSISTANT_CONFIG,
    AgentCapability.CONNECT,
    AgentCapability.STATUS_PAGES,
    AgentCapability.APPLY_SHARED,
    AgentCapability.COLLECTOR,
}


class Sender:
    @staticmethod
    def of(serves_consoles: bool) -> HeartbeatSender:
        sender: Any = HeartbeatSender.__new__(HeartbeatSender)
        sender.transport = SimpleNamespace(can_serve_consoles=lambda: serves_consoles)
        sender.consoles = SimpleNamespace(
            capabilities=lambda: [AgentCapability.CONSOLE, "operator/19.0"], serves_operators=True
        )
        return sender


def test_without_consoles_every_other_capability_is_announced() -> None:
    assert set(Sender.of(serves_consoles=False).capabilities()) == ALWAYS


def test_with_consoles_production_consoles_are_announced_too() -> None:
    announced = set(Sender.of(serves_consoles=True).capabilities())

    consoles = {
        AgentCapability.CONSOLE,
        AgentCapability.PRODUCTION_CONSOLE,
        AgentCapability.BRAIN_BUILD,
        AgentCapability.BRAIN_AUTOMATE,
        "operator/19.0",
    }
    assert announced == ALWAYS | consoles
