from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from dooservice_agent import updates
from dooservice_agent.errors import UpdateFailedError
from dooservice_agent.updates import FailedRelease, HealthReport, UpdatePolicy, Updater, UpdateRequest
from dooservice_transport.releases import AgentBinary, ReleaseManifest


@pytest.fixture(autouse=True)
def server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A server laid out under a temporary folder instead of /usr/local and /var/lib."""
    request_dir = tmp_path / "data" / "update"
    updater_dir = tmp_path / "updater"
    updater_dir.mkdir(parents=True)
    monkeypatch.setattr(updates, "REQUEST_DIR", request_dir)
    monkeypatch.setattr(updates, "REQUEST_FILE", request_dir / "request")
    monkeypatch.setattr(updates, "HEALTH_FILE", request_dir / "health.json")
    monkeypatch.setattr(updates, "UPDATER_DIR", updater_dir)
    monkeypatch.setattr(updates, "FAILED_FILE", updater_dir / "failed")
    monkeypatch.setattr(updates, "STAGED_BINARY", updater_dir / "staged")
    monkeypatch.setattr(updates, "INSTALLED_BINARY", tmp_path / "bin" / "dooservice-agent")
    monkeypatch.setattr(updates, "PREVIOUS_BINARY", tmp_path / "bin" / "dooservice-agent.previous")
    monkeypatch.setattr(updates, "HEALTH_TIMEOUT_SECONDS", 0.3)
    monkeypatch.setattr(updates, "HEALTH_POLL_SECONDS", 0.05)
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "dooservice-agent").write_bytes(b"old agent")
    return tmp_path


def release(**fields: object) -> ReleaseManifest:
    defaults: dict[str, object] = {
        "version": "1.85.0",
        "binaries": {"linux-amd64": AgentBinary(path="agent/1.85.0/dooservice-agent", sha256="0" * 64)},
        "rollout_percent": 100,
    }
    return ReleaseManifest(**{**defaults, **fields})


def updater(policy: UpdatePolicy | None = None, current: str = "1.84.0") -> Updater:
    return Updater("server-1", current, policy or UpdatePolicy(), "https://get.example.com")


def test_inside_the_window_it_installs() -> None:
    assert updater().decide(release(), requested=False, hour=3).install


def test_outside_the_window_it_waits() -> None:
    assert not updater().decide(release(), requested=False, hour=14).install


def test_an_urgent_release_does_not_wait_for_the_window() -> None:
    assert updater().decide(release(urgent=True), requested=False, hour=14).install


def test_the_window_can_wrap_past_midnight() -> None:
    policy = UpdatePolicy(window_start_hour=23, window_end_hour=2)
    assert policy.in_window(23)
    assert policy.in_window(1)
    assert not policy.in_window(2)


def test_nothing_to_do_when_already_current() -> None:
    assert not updater(current="1.85.0").decide(release(), requested=True, hour=3).install


def test_never_downgrades() -> None:
    assert not updater(current="1.90.0").decide(release(), requested=True, hour=3).install


def test_automatic_off_waits_for_the_panel() -> None:
    off = UpdatePolicy(automatic=False)
    assert not updater(off).decide(release(urgent=True), requested=False, hour=3).install
    assert updater(off).decide(release(), requested=True, hour=14).install


def test_below_the_minimum_installs_whatever_the_settings() -> None:
    off = UpdatePolicy(automatic=False)
    decision = updater(off).decide(release(min_version="1.85.0", rollout_percent=0), requested=False, hour=14)
    assert decision.install


def test_a_rollout_that_has_not_reached_this_server_waits() -> None:
    assert not updater().decide(release(rollout_percent=0), requested=False, hour=3).install
    assert updater().decide(release(rollout_percent=0, canary=["server-1"]), requested=False, hour=3).install


def test_a_release_rolled_back_here_is_not_retried_on_its_own() -> None:
    FailedRelease.remember("1.85.0")
    assert not updater().decide(release(), requested=False, hour=3).install
    assert updater().decide(release(), requested=True, hour=3).install


def test_the_request_is_taken_once() -> None:
    UpdateRequest.write()
    assert UpdateRequest.take()
    assert not UpdateRequest.take()


def test_the_health_report_is_not_read_through_a_link(server: Path) -> None:
    secret = server / "secret"
    secret.write_text('{"version": "1.85.0", "at": 9999999999}')
    updates.REQUEST_DIR.mkdir(parents=True, exist_ok=True)
    updates.HEALTH_FILE.symlink_to(secret)
    assert HealthReport.read() == ("", 0.0)


class FakeDownload:
    """The release host, serving `content` for any path."""

    def __init__(self, content: bytes) -> None:
        self.content = content

    async def __call__(self, release: ReleaseManifest) -> Path:
        binary = release.binary()
        if hashlib.sha256(self.content).hexdigest() != binary.sha256:
            raise UpdateFailedError("does not match the signed hash")
        updates.STAGED_BINARY.write_bytes(self.content)
        return updates.STAGED_BINARY


def signed_for(content: bytes) -> ReleaseManifest:
    digest = hashlib.sha256(content).hexdigest()
    return release(binaries={"linux-amd64": AgentBinary(path="agent/1.85.0/dooservice-agent", sha256=digest)})


async def test_a_healthy_agent_keeps_the_new_binary(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"new agent"))
    monkeypatch.setattr(Updater, "switch_to", staticmethod(lambda binary: (
        updates.os.replace(binary, updates.INSTALLED_BINARY), HealthReport.write("1.85.0"),
    )))
    await subject.install(signed_for(b"new agent"))
    assert updates.INSTALLED_BINARY.read_bytes() == b"new agent"
    assert updates.PREVIOUS_BINARY.read_bytes() == b"old agent"
    assert FailedRelease.read() == ""


async def test_an_agent_that_never_reports_healthy_is_rolled_back(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"broken agent"))
    monkeypatch.setattr(Updater, "switch_to", staticmethod(lambda binary: updates.os.replace(binary, updates.INSTALLED_BINARY)))
    with pytest.raises(UpdateFailedError):
        await subject.install(signed_for(b"broken agent"))
    assert updates.INSTALLED_BINARY.read_bytes() == b"old agent"
    assert FailedRelease.read() == "1.85.0"


async def test_a_download_that_does_not_match_changes_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    subject = updater()
    monkeypatch.setattr(subject, "download", FakeDownload(b"tampered"))
    with pytest.raises(UpdateFailedError):
        await subject.install(signed_for(b"the real one"))
    assert updates.INSTALLED_BINARY.read_bytes() == b"old agent"
