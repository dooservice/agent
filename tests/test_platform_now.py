"""«Update now» takes the published platform ahead of its ring, and only that one; a server
just installed takes it at once."""

from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from dooservice_transport.protocol.update_schedule import UpdateSchedule
from dooservice_transport.releases import ReleaseManifest

from dooservice_agent.daemon import platform as watched
from dooservice_agent.daemon.platform import PlatformWatcher
from dooservice_sdk.platform.requested import RequestedPlatform


def watcher(tmp_path: Path, platform: str, taken: str = "2026.10.01.0300") -> tuple[PlatformWatcher, list]:
    asked: list = []
    release = ReleaseManifest(version="1.0.0", binaries={}, platform=platform, rollout_percent=0)
    watching: Any = PlatformWatcher.__new__(PlatformWatcher)
    watching.agent_id = "customer-1"
    watching.orchestrator = "https://api.dooservice.sh"
    watching.sdk = SimpleNamespace(pins=SimpleNamespace(platform=taken))

    async def manifest() -> ReleaseManifest:
        return release

    async def converge(request) -> object:
        asked.append(request)
        return request

    watching.downloads = SimpleNamespace(manifest=manifest)
    watching.convergence = SimpleNamespace(converge=converge, state=None)
    watching.early = SimpleNamespace(enabled=lambda: False)
    watching.schedule = SimpleNamespace(read=UpdateSchedule)
    watching.requested = RequestedPlatform(tmp_path)
    watching.lock = asyncio.Lock()
    return watching, asked


async def test_a_platform_asked_for_is_taken_before_its_ring(tmp_path: Path) -> None:
    watching, asked = watcher(tmp_path, "2026.10.09.2018")
    await watching.round()
    await watching.take_now()
    assert watching.asked is not None
    await watching.asked
    assert [request.reached for request in asked] == [False, True]


async def test_the_next_platform_waits_for_its_ring_again(tmp_path: Path) -> None:
    RequestedPlatform(tmp_path).set("2026.10.09.2018")
    watching, asked = watcher(tmp_path, "2026.10.12.0300")
    await watching.round()
    assert asked[0].reached is False


async def test_a_server_just_installed_takes_the_platform_at_once(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(watched.EnvironmentRepository, "list_all", staticmethod(nothing))
    watching, asked = watcher(tmp_path, "2026.10.12.0300", taken="")
    await watching.round()
    assert (asked[0].reached, asked[0].in_window) == (True, True)


async def test_a_server_with_environments_waits_for_its_ring(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(watched.EnvironmentRepository, "list_all", staticmethod(one))
    watching, asked = watcher(tmp_path, "2026.10.12.0300", taken="")
    await watching.round()
    assert asked[0].reached is False


async def nothing() -> list:
    return []


async def one() -> list:
    return [object()]
