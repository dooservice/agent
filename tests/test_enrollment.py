from __future__ import annotations

import json
from pathlib import Path
import stat

import httpx
import pytest

from dooservice_agent.enrollment import EnrollmentClient, claim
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



# ── Spending the token ───────────────────────────────────────────────────────
#
# This is what `dooservice-agent enroll` drives, and what the installer calls
# during setup. It runs once, in front of someone, so it fails loudly.

CREDS = "-----BEGIN NATS USER JWT-----\nabc\n------END NATS USER JWT------\n"


def accepting_with_creds() -> Orchestrator:
    return Orchestrator(
        httpx.Response(200, json={
            "agent_id": "vps-1", "agent_pk": AGENT_PK, "org_id": ORG_ID, "nats_creds": CREDS,
        })
    )


async def test_claiming_stores_the_credential_and_the_claim(tmp_path: Path) -> None:
    orchestrator = accepting_with_creds()
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    state = await claim(client, "token-abc", "vps-1", tmp_path)

    assert state.org_id == ORG_ID
    assert (tmp_path / "nats.creds").read_text() == CREDS
    assert (tmp_path / "enrollment.json").exists()


async def test_the_credential_is_private(tmp_path: Path) -> None:
    client = EnrollmentClient(ORCHESTRATOR, transport=accepting_with_creds().transport())

    await claim(client, "token-abc", "vps-1", tmp_path)

    assert stat.S_IMODE((tmp_path / "nats.creds").stat().st_mode) == 0o600


async def test_claiming_against_an_older_orchestrator_still_records_it(tmp_path: Path) -> None:
    """No `nats_creds` means the server is still on shared passwords."""
    client = EnrollmentClient(ORCHESTRATOR, transport=Orchestrator.accepting().transport())

    state = await claim(client, "token-abc", "vps-1", tmp_path)

    assert state.org_id == ORG_ID
    assert not (tmp_path / "nats.creds").exists()


async def test_a_refused_token_writes_nothing_and_raises(tmp_path: Path) -> None:
    """Loud on purpose: someone is watching an installer, and can retry."""
    client = EnrollmentClient(
        ORCHESTRATOR, transport=Orchestrator.refusing(401, "enrollment_token_invalid", "nope").transport()
    )

    with pytest.raises(EnrollmentRejectedError):
        await claim(client, "token-abc", "vps-1", tmp_path)

    assert not (tmp_path / "nats.creds").exists()
    assert not (tmp_path / "enrollment.json").exists()
