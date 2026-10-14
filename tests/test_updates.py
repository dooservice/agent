from __future__ import annotations

import asyncio
from datetime import UTC, datetime
import hashlib
from pathlib import Path

from dooservice_transport.protocol.update_schedule import UpdateSchedule, UpdateWindow
from dooservice_transport.releases import AgentBinary, ReleaseManifest
import msgspec
import pytest

from dooservice_agent.errors import UpdateFailedError
from dooservice_agent.updates import (
    BusyReport,
    FailedRelease,
    HealthReport,
    Updater,
    UpdateRequest,
    UpdaterLimits,
    UpdaterPaths,
    UpdateRun,
)


@pytest.fixture(autouse=True)
def server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A server laid out under a temporary folder instead of /usr/local and /var/lib."""
    request_dir = tmp_path / "data" / "update"
    updater_dir = tmp_path / "updater"
    updater_dir.mkdir(parents=True)
    monkeypatch.setattr(UpdaterPaths, "REQUEST_DIR", request_dir)
    monkeypatch.setattr(UpdaterPaths, "REQUEST_FILE", request_dir / "request")
    monkeypatch.setattr(UpdaterPaths, "HEALTH_FILE", request_dir / "health.json")
    monkeypatch.setattr(UpdaterPaths, "BUSY_FILE", request_dir / "busy.json")
    monkeypatch.setattr(UpdaterPaths, "UPDATER_DIR", updater_dir)
    monkeypatch.setattr(UpdaterPaths, "FAILED_FILE", updater_dir / "failed")
    monkeypatch.setattr(UpdaterPaths, "STATE_FILE", updater_dir / "state.json")
    monkeypatch.setattr(UpdaterPaths, "STAGED_BINARY", updater_dir / "staged")
    monkeypatch.setattr(UpdaterPaths, "INSTALLED_BINARY", tmp_path / "bin" / "dooservice-agent")
    monkeypatch.setattr(UpdaterPaths, "PREVIOUS_BINARY", tmp_path / "bin" / "dooservice-agent.previous")
    monkeypatch.setattr(UpdaterPaths, "GITD_BINARY", tmp_path / "bin" / "dooservice-gitd")
    monkeypatch.setattr(UpdaterLimits, "HEALTH_TIMEOUT_SECONDS", 0.3)
    monkeypatch.setattr(UpdaterLimits, "HEALTH_POLL_SECONDS", 0.05)
    monkeypatch.setattr(UpdaterLimits, "IDLE_WAIT_SECONDS", 0.3)
    monkeypatch.setattr(UpdaterLimits, "IDLE_POLL_SECONDS", 0.05)
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "dooservice-agent").write_bytes(b"old agent")
    return tmp_path


def release(**fields: object) -> ReleaseManifest:
    manifest = ReleaseManifest(
        version="1.85.0",
        binaries={"linux-amd64": AgentBinary(path="agent/1.85.0/dooservice-agent", sha256="0" * 64)},
        rollout_percent=100,
    )
    return msgspec.structs.replace(manifest, **fields)


#: A server whose agent restarts only between 02:00 and 05:00 UTC.
NIGHTLY = UpdateSchedule(timezone="UTC", agent_window=UpdateWindow(2, 5))


def at(hour: int) -> datetime:
    return datetime(2026, 10, 9, hour, 30, tzinfo=UTC)


def updater(schedule: UpdateSchedule = NIGHTLY, current: str = "1.84.0") -> Updater:
    return Updater("server-1", current, schedule, "https://get.example.com", gitd_socket=Path("/nowhere"))


def test_inside_the_window_it_installs() -> None:
    assert updater().decide(release(), requested=False, now=at(3)).install


def test_outside_the_window_it_waits() -> None:
    assert not updater().decide(release(), requested=False, now=at(14)).install


def test_an_urgent_release_does_not_wait_for_the_window() -> None:
    assert updater().decide(release(urgent=True), requested=False, now=at(14)).install


def test_the_window_can_wrap_past_midnight() -> None:
    window = UpdateWindow(23, 2)
    assert window.contains(23)
    assert window.contains(1)
    assert not window.contains(2)


def test_nothing_to_do_when_already_current() -> None:
    assert not updater(current="1.85.0").decide(release(), requested=True, now=at(3)).install


def test_never_downgrades() -> None:
    assert not updater(current="1.90.0").decide(release(), requested=True, now=at(3)).install


def test_automatic_off_waits_for_the_panel() -> None:
    off = UpdateSchedule(timezone="UTC", automatic=False)
    assert not updater(off).decide(release(urgent=True), requested=False, now=at(3)).install
    assert updater(off).decide(release(), requested=True, now=at(14)).install


def test_below_the_minimum_installs_whatever_the_settings() -> None:
    off = UpdateSchedule(timezone="UTC", automatic=False)
    decision = updater(off).decide(release(min_version="1.85.0", rollout_percent=0), requested=False, now=at(14))
    assert decision.install


def test_a_rollout_that_has_not_reached_this_server_waits() -> None:
    assert not updater().decide(release(rollout_percent=0), requested=False, now=at(3)).install
    assert updater().decide(release(rollout_percent=0, canary=["server-1"]), requested=False, now=at(3)).install


def test_a_release_rolled_back_here_is_not_retried_on_its_own() -> None:
    FailedRelease.remember("1.85.0")
    assert not updater().decide(release(), requested=False, now=at(3)).install
    assert updater().decide(release(), requested=True, now=at(3)).install


def test_the_request_is_taken_once() -> None:
    UpdateRequest.write()
    assert UpdateRequest.take()
    assert not UpdateRequest.take()


def test_the_health_report_is_not_read_through_a_link(server: Path) -> None:
    secret = server / "secret"
    secret.write_text('{"version": "1.85.0", "at": 9999999999}')
    UpdaterPaths.REQUEST_DIR.mkdir(parents=True, exist_ok=True)
    UpdaterPaths.HEALTH_FILE.symlink_to(secret)
    assert HealthReport.read() == ("", 0.0)


class FakeDownload:
    """The release host, serving `content` for any path."""

    def __init__(self, content: bytes) -> None:
        self.content = content

    async def __call__(self, release: ReleaseManifest) -> Path:
        binary = release.binary()
        if hashlib.sha256(self.content).hexdigest() != binary.sha256:
            raise UpdateFailedError("does not match the signed hash")
        UpdaterPaths.STAGED_BINARY.write_bytes(self.content)
        return UpdaterPaths.STAGED_BINARY


def signed_for(content: bytes) -> ReleaseManifest:
    digest = hashlib.sha256(content).hexdigest()
    return release(binaries={"linux-amd64": AgentBinary(path="agent/1.85.0/dooservice-agent", sha256=digest)})


async def test_a_healthy_agent_keeps_the_new_binary(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"new agent"))
    monkeypatch.setattr(
        Updater,
        "switch_to",
        staticmethod(
            lambda binary: (
                binary.replace(UpdaterPaths.INSTALLED_BINARY),
                HealthReport.write("1.85.0"),
            )
        ),
    )
    await subject.install(signed_for(b"new agent"))
    assert UpdaterPaths.INSTALLED_BINARY.read_bytes() == b"new agent"
    assert UpdaterPaths.PREVIOUS_BINARY.read_bytes() == b"old agent"
    assert FailedRelease.read() == ""


async def test_an_agent_that_never_reports_healthy_is_rolled_back(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"broken agent"))
    installs = staticmethod(lambda binary: binary.replace(UpdaterPaths.INSTALLED_BINARY))
    monkeypatch.setattr(Updater, "switch_to", installs)
    with pytest.raises(UpdateFailedError):
        await subject.install(signed_for(b"broken agent"))
    assert UpdaterPaths.INSTALLED_BINARY.read_bytes() == b"old agent"
    assert FailedRelease.read() == "1.85.0"


async def test_a_download_that_does_not_match_changes_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"tampered"))
    with pytest.raises(UpdateFailedError):
        await subject.install(signed_for(b"the real one"))
    assert UpdaterPaths.INSTALLED_BINARY.read_bytes() == b"old agent"


def test_a_server_that_asked_to_go_early_gets_the_early_ring() -> None:
    early = Updater(
        "customer",
        "1.84.0",
        NIGHTLY,
        "https://get.example.com",
        early=True,
        gitd_socket=Path("/nowhere"),
    )
    assert not early.decide(release(rollout_percent=0), requested=False, now=at(3)).install
    assert early.decide(release(rollout_percent=0, early=True), requested=False, now=at(3)).install


def test_gitd_is_downloaded_before_the_agent_is_touched(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"new agent"))

    async def unreachable(release: ReleaseManifest) -> Path:
        raise UpdateFailedError("the gitd could not be downloaded")

    monkeypatch.setattr(subject.gitd, "stage", unreachable)
    with pytest.raises(UpdateFailedError):
        asyncio.run(subject.install(signed_for(b"new agent")))
    assert UpdaterPaths.INSTALLED_BINARY.read_bytes() == b"old agent"


def test_there_has_to_be_room_to_stage_a_release(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(UpdaterLimits, "MIN_FREE_BYTES", 2**62)
    assert UpdateRun.room_left().startswith("disk:")


async def test_a_busy_agent_is_not_restarted_and_a_request_is_kept(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"new agent"))
    restarts: list[Path] = []
    monkeypatch.setattr(Updater, "switch_to", staticmethod(restarts.append))

    async def manifest() -> ReleaseManifest:
        return signed_for(b"new agent")

    monkeypatch.setattr(subject.downloads, "manifest", manifest)
    BusyReport.write(["env.clone"])
    decision = await UpdateRun(subject).run(requested=True)
    assert not decision.install
    assert restarts == []
    assert UpdaterPaths.INSTALLED_BINARY.read_bytes() == b"old agent"
    assert UpdateRequest.take()


async def test_the_agent_finishing_its_job_lets_the_update_go_on(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"new agent"))
    monkeypatch.setattr(
        Updater,
        "switch_to",
        staticmethod(
            lambda binary: (
                binary.replace(UpdaterPaths.INSTALLED_BINARY),
                HealthReport.write("1.85.0"),
            )
        ),
    )
    BusyReport.write(["env.clone"])
    asyncio.get_running_loop().call_later(0.1, BusyReport.write, [])
    await subject.install(signed_for(b"new agent"))
    assert UpdaterPaths.INSTALLED_BINARY.read_bytes() == b"new agent"


def test_a_report_the_agent_stopped_writing_is_not_waited_for(monkeypatch: pytest.MonkeyPatch) -> None:
    BusyReport.write(["env.clone"])
    monkeypatch.setattr(UpdaterLimits, "BUSY_STALE_SECONDS", 0)
    assert BusyReport.read() == []


def test_an_agent_without_a_window_of_its_own_updates_at_any_hour() -> None:
    assert updater(UpdateSchedule(timezone="UTC")).decide(release(), requested=False, now=at(14)).install


def test_the_agent_window_is_read_in_the_servers_time_zone() -> None:
    lima = UpdateSchedule(timezone="America/Lima", agent_window=UpdateWindow(2, 5))
    assert updater(lima).decide(release(), requested=False, now=at(8)).install
    assert not updater(lima).decide(release(), requested=False, now=at(3)).install
