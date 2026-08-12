from __future__ import annotations

import json
from pathlib import Path
import stat

import httpx
import pytest

from dooservice_agent.enrollment import AgentEnrollment, EnrollmentClient, EnrollmentState
from dooservice_agent.errors import (
    AgentAlreadyOwnedError,
    EnrollmentRejectedError,
    OrchestratorUnreachableError,
    OrchestratorUrlMissingError,
)

ORCHESTRATOR = "https://app.example.com"
AGENT_PK = "6f1d8a3e-0000-4000-8000-000000000001"
ORG_ID = "6f1d8a3e-0000-4000-8000-000000000002"


class Orchestrator:
    """A stand-in for the orchestrator's /agents/enroll endpoint. Its replies mirror
    the real ones: 200 with the claim, or an RFC 9457 problem document."""

    def __init__(self, response: httpx.Response) -> None:
        self.response = response
        self.requests: list[httpx.Request] = []

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handle)

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        return self.response

    @classmethod
    def accepting(cls, agent_id: str = "vps-1") -> Orchestrator:
        return cls(httpx.Response(200, json={"agent_pk": AGENT_PK, "agent_id": agent_id, "org_id": ORG_ID}))

    @classmethod
    def refusing(cls, status: int, code: str, detail: str) -> Orchestrator:
        return cls(httpx.Response(status, json={"code": code, "detail": detail, "title": "Nope", "status": status}))


async def test_enrolling_returns_the_claim() -> None:
    orchestrator = Orchestrator.accepting()
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    answer = await client.enroll("token-abc", "vps-1")

    assert answer.state.agent_pk == AGENT_PK
    assert answer.state.org_id == ORG_ID
    request = orchestrator.requests[0]
    assert str(request.url) == f"{ORCHESTRATOR}/api/v2/agents/enroll"
    assert json.loads(request.read()) == {"token": "token-abc", "agent_id": "vps-1"}


async def test_a_refused_token_raises_with_the_orchestrators_reason() -> None:
    orchestrator = Orchestrator.refusing(401, "enrollment_token_invalid", "this enrollment token is not valid")
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    with pytest.raises(EnrollmentRejectedError, match="not valid"):
        await client.enroll("spent", "vps-1")


async def test_an_agent_owned_elsewhere_says_so() -> None:
    orchestrator = Orchestrator.refusing(409, "agent_already_owned", "belongs to another organization")
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    with pytest.raises(AgentAlreadyOwnedError, match="unique agent_id"):
        await client.enroll("token-abc", "ubuntu-server")


async def test_an_unreachable_orchestrator_is_its_own_failure() -> None:
    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused")

    client = EnrollmentClient(ORCHESTRATOR, transport=httpx.MockTransport(refuse))

    with pytest.raises(OrchestratorUnreachableError, match="connection refused"):
        await client.enroll("token-abc", "vps-1")


async def test_enrolling_without_a_url_is_refused_before_any_request() -> None:
    with pytest.raises(OrchestratorUrlMissingError):
        await EnrollmentClient("").enroll("token-abc", "vps-1")


async def test_startup_records_the_claim_and_never_replays_it(tmp_path: Path) -> None:
    orchestrator = Orchestrator.accepting()
    enrollment = AgentEnrollment(ORCHESTRATOR, "token-abc", tmp_path, transport=orchestrator.transport())

    first = await enrollment.run("vps-1")
    assert first is not None
    assert EnrollmentState.load(tmp_path) is not None

    second = await enrollment.run("vps-1")
    assert second is not None
    assert second.org_id == ORG_ID
    # The token is single use: a restart must not spend it again.
    assert len(orchestrator.requests) == 1


async def test_startup_without_a_token_does_nothing(tmp_path: Path) -> None:
    orchestrator = Orchestrator.accepting()
    enrollment = AgentEnrollment(ORCHESTRATOR, "", tmp_path, transport=orchestrator.transport())

    assert await enrollment.run("vps-1") is None
    assert orchestrator.requests == []


async def test_a_failed_enrollment_lets_the_agent_start(tmp_path: Path) -> None:
    """An agent that cannot enroll still runs — it lands unclaimed, and exiting would
    leave a server nobody can reach to fix it."""
    orchestrator = Orchestrator.refusing(401, "enrollment_token_invalid", "this enrollment token is not valid")
    enrollment = AgentEnrollment(ORCHESTRATOR, "spent", tmp_path, transport=orchestrator.transport())

    assert await enrollment.run("vps-1") is None
    assert EnrollmentState.load(tmp_path) is None


async def test_a_renamed_agent_enrolls_again(tmp_path: Path) -> None:
    EnrollmentState(agent_id="old-name", agent_pk=AGENT_PK, org_id=ORG_ID, enrolled_at="2026-01-01T00:00:00Z").save(
        tmp_path
    )
    orchestrator = Orchestrator.accepting(agent_id="new-name")
    enrollment = AgentEnrollment(ORCHESTRATOR, "token-abc", tmp_path, transport=orchestrator.transport())

    state = await enrollment.run("new-name")

    assert state is not None
    assert state.agent_id == "new-name"
    assert len(orchestrator.requests) == 1


# ── The credential that comes with the claim ─────────────────────────────────
#
# Under operator mode enrollment is the only chance a fresh server has to receive
# one. With no credential it cannot reach NATS, NATS is where every later one
# arrives, and the token that would fetch another is already spent.

async def test_the_credential_that_comes_with_the_claim_is_stored(tmp_path: Path) -> None:
    creds = "-----BEGIN NATS USER JWT-----\nabc\n------END NATS USER JWT------\n"
    orchestrator = Orchestrator(
        httpx.Response(200, json={
            "agent_id": "vps-1", "agent_pk": AGENT_PK, "org_id": ORG_ID, "nats_creds": creds,
        })
    )
    enrollment = AgentEnrollment(ORCHESTRATOR, "token-abc", tmp_path, transport=orchestrator.transport())

    await enrollment.run("vps-1")

    stored = tmp_path / "nats.creds"
    assert stored.read_text() == creds
    assert stat.S_IMODE(stored.stat().st_mode) == 0o600


async def test_enrolling_without_a_credential_still_records_the_claim(tmp_path: Path) -> None:
    """`nats.mode` is still `password`: the shared user works, so none is issued."""
    orchestrator = Orchestrator.accepting()
    enrollment = AgentEnrollment(ORCHESTRATOR, "token-abc", tmp_path, transport=orchestrator.transport())

    state = await enrollment.run("vps-1")

    assert state is not None
    assert not (tmp_path / "nats.creds").exists()


async def test_a_refused_enrollment_writes_nothing(tmp_path: Path) -> None:
    orchestrator = Orchestrator.refusing(401, "enrollment_token_invalid", "nope")
    enrollment = AgentEnrollment(ORCHESTRATOR, "token-abc", tmp_path, transport=orchestrator.transport())

    assert await enrollment.run("vps-1") is None
    assert not (tmp_path / "nats.creds").exists()
