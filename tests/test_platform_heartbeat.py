"""What the heartbeat says of the platform is the whole round, and not a copy of some of it."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from dooservice_transport.protocol.server_state import GitdState, PlatformState
from dooservice_transport.protocol.update_schedule import UpdateSchedule
import pytest

from dooservice_agent.daemon import heartbeat_platform as platform_module
from dooservice_agent.daemon.platform import PlatformWatcher

LIMA = UpdateSchedule(timezone="America/Lima")


def test_the_revisions_of_the_round_reach_the_heartbeat(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(platform_module.FailedRelease, "read", staticmethod(lambda: ""))
    monkeypatch.setattr(platform_module.UpdaterState, "read", staticmethod(platform_module.UpdaterState))
    watcher: Any = PlatformWatcher.__new__(PlatformWatcher)
    watcher.early = SimpleNamespace(enabled=lambda: False)
    watcher.schedule = SimpleNamespace(read=lambda: LIMA)
    watcher.convergence = SimpleNamespace(
        state=PlatformState(
            adopted="2026.10.09.1653",
            environment_revisions={"e1": "18.0-20261009"},
            odoo_revisions={"18.0": "18.0-20261009"},
        )
    )

    sent = watcher.state(GitdState(installed=True, version="0.2.0"))

    assert sent.adopted == "2026.10.09.1653"
    assert sent.environment_revisions == {"e1": "18.0-20261009"}
    assert sent.odoo_revisions == {"18.0": "18.0-20261009"}
    assert sent.components["gitd"].running == "0.2.0"
    assert sent.schedule == LIMA
