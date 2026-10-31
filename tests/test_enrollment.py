from __future__ import annotations

import base64
import json
from pathlib import Path
import socket
import stat

from dooservice_transport.user_key import UserKey
import httpx
import pytest

from dooservice_agent.cli.commands.enroll import EnrollCommands
from dooservice_agent.config import AgentConfig
from dooservice_agent.enrollment import EnrollmentClaim, EnrollmentClient, EnrollmentState, ProxySettings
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
    assert json.loads(request.read()) == {"token": "token-abc", "agent_id": "vps-1", "private": False, "public_key": ""}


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


#
# This is what `dooservice-agent enroll` drives, and what the installer calls
# during setup. It runs once, in front of someone, so it fails loudly.

CREDS = "-----BEGIN NATS USER JWT-----\nabc\n------END NATS USER JWT------\n"


def accepting_with_creds() -> Orchestrator:
    return Orchestrator(
        httpx.Response(
            200,
            json={
                "agent_id": "vps-1",
                "agent_pk": AGENT_PK,
                "org_id": ORG_ID,
                "nats_creds": CREDS,
            },
        )
    )


async def test_claiming_stores_the_credential_and_the_claim(tmp_path: Path) -> None:
    orchestrator = accepting_with_creds()
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    state = await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    assert state.org_id == ORG_ID
    assert (tmp_path / "nats.creds").read_text() == CREDS
    assert (tmp_path / "enrollment.json").exists()


async def test_the_credential_is_private(tmp_path: Path) -> None:
    client = EnrollmentClient(ORCHESTRATOR, transport=accepting_with_creds().transport())

    await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    assert stat.S_IMODE((tmp_path / "nats.creds").stat().st_mode) == 0o600


async def test_claiming_against_an_older_orchestrator_still_records_it(tmp_path: Path) -> None:
    """No `nats_creds` means the server is still on shared passwords."""
    client = EnrollmentClient(ORCHESTRATOR, transport=Orchestrator.accepting().transport())

    state = await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    assert state.org_id == ORG_ID
    assert not (tmp_path / "nats.creds").exists()


async def test_a_refused_token_writes_nothing_and_raises(tmp_path: Path) -> None:
    """Loud on purpose: someone is watching an installer, and can retry."""
    client = EnrollmentClient(
        ORCHESTRATOR, transport=Orchestrator.refusing(401, "enrollment_token_invalid", "nope").transport()
    )

    with pytest.raises(EnrollmentRejectedError):
        await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    assert not (tmp_path / "nats.creds").exists()
    assert not (tmp_path / "enrollment.json").exists()


# Enrollment is the cold start: this machine has no NATS identity yet, and its proxy
# needs a hostname before it can ask for a certificate. So the reply carries the
# domain — and, as the assertions below insist, nothing else.


def accepting_with_proxy(proxy: dict | None) -> Orchestrator:
    body: dict = {"agent_pk": AGENT_PK, "agent_id": "vps-1", "org_id": ORG_ID}
    if proxy is not None:
        body["proxy"] = proxy
    return Orchestrator(httpx.Response(200, json=body))


PROXY = {
    "base_domain": "clientes.example.com",
    "secondary_domains": ["otro.example.com"],
    "acme_email": "ops@example.com",
    "staging": False,
    "dashboard_enabled": False,
    "dashboard_domain": "",
}


async def test_the_domain_is_kept_for_bootstrap_to_read(tmp_path: Path) -> None:
    """`bootstrap configure` runs minutes later in the installer, and again on every
    reconfigure. It reads this file rather than asking, because there is no longer
    anybody on this machine who gets to decide the answer."""
    orchestrator = accepting_with_proxy(PROXY)
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    stored = ProxySettings.load(tmp_path)
    assert stored is not None
    assert stored.base_domain == "clientes.example.com"
    assert stored.secondary_domains == ["otro.example.com"]
    assert stored.acme_email == "ops@example.com"


async def test_where_its_certificates_come_from_is_kept_too(tmp_path: Path) -> None:
    """The one thing this machine cannot work out for itself. Behind a VPN it can
    never answer an HTTP-01 challenge, and only the orchestrator knows which network
    it said it was on when it was claimed."""
    orchestrator = accepting_with_proxy(PROXY | {"tls_mode": "supplied"})
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path, private=True)

    stored = ProxySettings.load(tmp_path)
    assert stored is not None
    assert stored.tls_mode == "supplied"


async def test_an_older_orchestrator_that_says_nothing_about_tls_answers_the_challenge(
    tmp_path: Path,
) -> None:
    """What every server did before this field existed, and what a public one does."""
    orchestrator = accepting_with_proxy(PROXY)
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    stored = ProxySettings.load(tmp_path)
    assert stored is not None
    assert stored.tls_mode == "acme_http"


async def test_an_orchestrator_with_no_domain_configured_is_not_a_failure(tmp_path: Path) -> None:
    """A development install has no platform domain. The server still enrols, still
    connects, and serves over HTTP — refusing here would make the domain mandatory
    for reasons that have nothing to do with owning a server."""
    orchestrator = accepting_with_proxy(None)
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    assert ProxySettings.load(tmp_path) is None
    assert EnrollmentState.load(tmp_path) is not None


async def test_nothing_the_orchestrator_sends_is_a_dns_credential(tmp_path: Path) -> None:
    """The reason the domain moved up in the first place. A credential added to this
    reply would land in a file on hardware the customer administers, which is exactly
    where it used to be."""
    orchestrator = accepting_with_proxy(PROXY)
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    written = (tmp_path / "proxy.json").read_text().lower()
    assert "token" not in written
    assert "cloudflare" not in written
    assert "api_key" not in written


class TestTheNameItIsClaimedUnder:
    """The claim decides the identity, and the credentials are issued for it.

    Claiming under the hostname while the daemon runs under another name is not a
    cosmetic mismatch: the credentials name the subjects of the server that was
    claimed, so the agent connects and is refused every subscription.
    """

    def test_the_name_given_wins(self) -> None:
        assert EnrollCommands.identity("northwind-vpn", AgentConfig(agent_id="from-config")) == "northwind-vpn"

    def test_without_one_the_config_decides(self) -> None:
        assert EnrollCommands.identity("  ", AgentConfig(agent_id="from-config")) == "from-config"

    def test_with_neither_it_is_the_hostname(self) -> None:
        assert EnrollCommands.identity("", AgentConfig()) == socket.gethostname()

    def test_the_installer_hands_the_name_to_the_claim(self) -> None:
        """Otherwise --name only reaches the config file, written after the claim."""
        installer = (Path(__file__).resolve().parents[1] / "install.sh").read_text()
        claim = installer[installer.index('BINARY_NAME}" enroll') :][:400]

        assert "--name" in claim.splitlines()[1]


async def test_a_private_server_says_so_when_it_claims_its_token() -> None:
    """The installer is the only place that knows what network the machine is on."""
    orchestrator = Orchestrator.accepting("portatil")
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    await client.enroll("token-abc", "portatil", private=True)

    assert json.loads(orchestrator.requests[0].read())["private"] is True


async def test_claiming_sends_its_own_key_and_keeps_the_seed_here(tmp_path: Path) -> None:
    """Only the public half travels; the JWT for it is put together with the seed on disk."""
    key = UserKey(tmp_path / "nats.seed")
    public_key = key.ensure()
    body = base64.urlsafe_b64encode(json.dumps({"sub": public_key}).encode()).decode().rstrip("=")
    orchestrator = Orchestrator(
        httpx.Response(
            200,
            json={
                "agent_id": "vps-1",
                "agent_pk": AGENT_PK,
                "org_id": ORG_ID,
                "nats_jwt": f"e30.{body}.sig",
                "nats_url": "tls://nats.dooservice.sh:4443",
            },
        )
    )
    client = EnrollmentClient(ORCHESTRATOR, transport=orchestrator.transport())

    await EnrollmentClaim.claim(client, "token-abc", "vps-1", tmp_path)

    sent = json.loads(orchestrator.requests[0].read())
    assert sent["public_key"] == public_key
    assert key.seed() not in json.dumps(sent)
    assert key.holds((tmp_path / "nats.creds").read_text())
    assert (tmp_path / "nats.url").read_text().strip() == "tls://nats.dooservice.sh:4443"
