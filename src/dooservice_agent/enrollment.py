"""Enrollment — how this server tells the orchestrator which organization owns it.

The orchestrator registers any agent that sends a heartbeat, but leaves it `unclaimed`:
a heartbeat proves an agent exists, never who owns it. Enrolling exchanges a one-time
token, issued in the dashboard by the owning organization, for ownership of this agent.

The token is spent by the first successful call, so the result is recorded in
`{data_dir}/enrollment.json` and every later start is a no-op.
"""

from __future__ import annotations

from datetime import UTC, datetime
import logging
from pathlib import Path

from dooservice_transport.credentials import CredentialsFile
from dooservice_transport.user_key import UserKey
import httpx
import msgspec

from dooservice_models import TlsMode
from dooservice_sdk.nats_endpoint import NatsEndpoint

from .constants import (
    CREDS_FILENAME,
    ENROLL_PATH,
    ENROLL_TIMEOUT_SECONDS,
    NATS_URL_FILENAME,
    PROXY_FILENAME,
    SEED_FILENAME,
    STATE_FILENAME,
)
from .errors import (
    AgentAlreadyOwnedError,
    EnrollmentRejectedError,
    OrchestratorUnreachableError,
    OrchestratorUrlMissingError,
)

log = logging.getLogger(__name__)


class EnrollmentState(msgspec.Struct):
    """What the orchestrator answered, kept so a restart does not replay a spent token."""

    agent_id: str
    agent_pk: str
    org_id: str
    enrolled_at: str

    @classmethod
    def path_for(cls, data_dir: Path) -> Path:
        return data_dir / STATE_FILENAME

    @classmethod
    def load(cls, data_dir: Path) -> EnrollmentState | None:
        path = cls.path_for(data_dir)
        if not path.exists():
            return None
        return msgspec.json.decode(path.read_bytes(), type=cls)

    def save(self, data_dir: Path) -> None:
        data_dir.mkdir(parents=True, exist_ok=True)
        self.path_for(data_dir).write_bytes(msgspec.json.encode(self))


class ProxySettings(msgspec.Struct):
    """The domain this server serves, as the orchestrator handed it over.

    Kept on disk so `bootstrap configure` — which runs minutes later in the
    installer, and again on any later reconfigure — has something to read. This is
    the cold start: the machine has no NATS identity yet when it asks, and its proxy
    needs a hostname before it can ask for a certificate.

    There is no credential in here. The orchestrator holds the DNS token and has
    already created the record, so the proxy answers an HTTP-01 challenge with
    nothing to authenticate.

    `tls_mode` is the one thing this server could not work out for itself: a machine
    on a private network cannot answer that challenge at all, and only the
    orchestrator knows which network it said it was on when it was claimed.
    """

    base_domain: str = ""
    secondary_domains: list[str] = msgspec.field(default_factory=list)
    acme_email: str = ""
    staging: bool = False
    dashboard_enabled: bool = False
    dashboard_domain: str = ""
    tls_mode: str = str(TlsMode.ACME_HTTP)

    @classmethod
    def path_for(cls, data_dir: Path) -> Path:
        return data_dir / PROXY_FILENAME

    @classmethod
    def load(cls, data_dir: Path) -> ProxySettings | None:
        path = cls.path_for(data_dir)
        if not path.exists():
            return None
        return msgspec.json.decode(path.read_bytes(), type=cls)

    def save(self, data_dir: Path) -> None:
        data_dir.mkdir(parents=True, exist_ok=True)
        self.path_for(data_dir).write_bytes(msgspec.json.encode(self))


class Enrolled(msgspec.Struct):
    """The answer to an enrollment: who this agent is, how it talks to NATS, and
    what domain it serves.

    `nats_jwt` is the JWT for the key this agent made and sent; `nats_creds` a whole
    document, from an orchestrator that does not issue for an agent's own key yet.
    `nats_url` is where to reach NATS, empty for the address the installer wrote."""

    state: EnrollmentState
    nats_creds: str | None = None
    nats_jwt: str = ""
    nats_url: str = ""
    proxy: ProxySettings | None = None


class EnrollmentClient:
    """Talks to the orchestrator's HTTP API. This is the one exchange that does not go
    over NATS: the agent has no NATS identity to trust yet, and the token is the
    credential."""

    def __init__(
        self,
        orchestrator_url: str,
        timeout: int = ENROLL_TIMEOUT_SECONDS,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.orchestrator_url = orchestrator_url.rstrip("/")
        self.timeout = timeout
        self.transport = transport

    async def enroll(self, token: str, agent_id: str, private: bool = False, public_key: str = "") -> Enrolled:
        if not self.orchestrator_url:
            raise OrchestratorUrlMissingError()
        url = f"{self.orchestrator_url}{ENROLL_PATH}"
        payload = {"token": token, "agent_id": agent_id, "private": private, "public_key": public_key}
        try:
            async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
                response = await client.post(url, json=payload)
        except httpx.HTTPError as error:
            raise OrchestratorUnreachableError(url, str(error)) from error
        return self.read_reply(response, agent_id)

    def read_reply(self, response: httpx.Response, agent_id: str) -> Enrolled:
        if response.is_success:
            body = response.json()
            return Enrolled(
                state=EnrollmentState(
                    agent_id=body["agent_id"],
                    agent_pk=body["agent_pk"],
                    org_id=body["org_id"],
                    enrolled_at=datetime.now(UTC).isoformat(),
                ),
                nats_creds=body.get("nats_creds"),
                nats_jwt=body.get("nats_jwt") or "",
                nats_url=body.get("nats_url") or "",
                proxy=msgspec.convert(body["proxy"], ProxySettings) if body.get("proxy") else None,
            )
        detail = self.describe(response)
        match response.status_code:
            case 409:
                raise AgentAlreadyOwnedError(agent_id)
            case _:
                raise EnrollmentRejectedError(detail)

    def describe(self, response: httpx.Response) -> str:
        """The orchestrator answers with an RFC 9457 problem document."""
        try:
            problem = response.json()
        except ValueError:
            return f"HTTP {response.status_code}"
        return problem.get("detail") or problem.get("title") or f"HTTP {response.status_code}"


class EnrollmentClaim:
    """Claiming an enrollment token."""

    @staticmethod
    async def claim(
        client: EnrollmentClient,
        token: str,
        agent_id: str,
        data_dir: Path,
        private: bool = False,
    ) -> EnrollmentState:
        """Spend the token and keep what it bought.

        The key is this agent's own, made here before asking, and only its public half is
        sent. The credential is written before the enrollment is recorded. The other order
        leaves a server that believes it is claimed, holds nothing to connect with, and
        has spent the token that would have fetched another.

        Raises rather than swallowing: this runs from a terminal during install, where
        a failure someone can read and retry beats a server that quietly came up
        unclaimed.
        """
        key = UserKey(data_dir / SEED_FILENAME)
        answer = await client.enroll(token, agent_id, private, key.ensure())

        document = key.creds_for(answer.nats_jwt) if answer.nats_jwt else answer.nats_creds
        if document:
            CredentialsFile.write(data_dir / CREDS_FILENAME, document)
            log.info("Received NATS credentials, stored at %s", data_dir / CREDS_FILENAME)
        if answer.nats_url:
            NatsEndpoint(data_dir / NATS_URL_FILENAME).remember(answer.nats_url)

        if answer.proxy is not None:
            answer.proxy.save(data_dir)
            log.info("This server serves %s", answer.proxy.base_domain)

        answer.state.save(data_dir)
        log.info("Agent %s enrolled with organization %s", agent_id, answer.state.org_id)
        return answer.state
