"""The heartbeat measures what each environment runs now, and goes out anyway if Docker cannot say."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from dooservice_transport.protocol.server_state import GitdState, PlatformState
from dooservice_transport.protocol.update_schedule import UpdateSchedule
import pytest

from dooservice_agent.daemon import heartbeat_platform as platform_module
from dooservice_agent.daemon.platform import PlatformWatcher


class Live:
    def __init__(self, revisions: dict[str, str] | None) -> None:
        self.state = PlatformState(environment_revisions={"prod": "19.0-20261015"})
        self.revisions = revisions

    async def live(self) -> PlatformState:
        if self.revisions is None:
            raise RuntimeError("docker is gone")
        self.state.environment_revisions = self.revisions
        return self.state


def watcher(convergence: Live, monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.setattr(platform_module.FailedRelease, "read", staticmethod(lambda: ""))
    monkeypatch.setattr(platform_module.UpdaterState, "read", staticmethod(platform_module.UpdaterState))
    found: Any = PlatformWatcher.__new__(PlatformWatcher)
    found.convergence = convergence
    found.early = SimpleNamespace(enabled=lambda: False)
    found.schedule = SimpleNamespace(read=lambda: UpdateSchedule(timezone="America/Lima"))
    return found


async def test_a_new_image_taken_between_rounds_shows_on_the_next_heartbeat(monkeypatch: pytest.MonkeyPatch) -> None:
    sent = await watcher(Live({"prod": "19.0-20261015-2"}), monkeypatch).live_state(GitdState())

    assert sent.environment_revisions == {"prod": "19.0-20261015-2"}


async def test_without_docker_the_heartbeat_keeps_the_last_rounds_images(monkeypatch: pytest.MonkeyPatch) -> None:
    sent = await watcher(Live(None), monkeypatch).live_state(GitdState())

    assert sent.environment_revisions == {"prod": "19.0-20261015"}
