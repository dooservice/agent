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

from dooservice_transport import credentials
import httpx
import msgspec

from .errors import (
    AgentAlreadyOwnedError,
    EnrollmentRejectedError,
    OrchestratorUnreachableError,
    OrchestratorUrlMissingError,
)

log = logging.getLogger(__name__)

ENROLL_PATH = "/api/v2/agents/enroll"
ENROLL_TIMEOUT_SECONDS = 30
STATE_FILENAME = "enrollment.json"
CREDS_FILENAME = "nats.creds"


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


class Enrolled(msgspec.Struct):
    """The answer to an enrollment: who this agent is, and how it talks to NATS."""

    state: EnrollmentState
    nats_creds: str | None = None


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

    async def enroll(self, token: str, agent_id: str) -> Enrolled:
        if not self.orchestrator_url:
            raise OrchestratorUrlMissingError()
        url = f"{self.orchestrator_url}{ENROLL_PATH}"
        try:
            async with httpx.AsyncClient(timeout=self.timeout, transport=self.transport) as client:
                response = await client.post(url, json={"token": token, "agent_id": agent_id})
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


async def claim(
    client: EnrollmentClient,
    token: str,
    agent_id: str,
    data_dir: Path,
) -> EnrollmentState:
    """Spend the token and keep what it bought.

    The credential is written before the enrollment is recorded. The other order
    leaves a server that believes it is claimed, holds nothing to connect with, and
    has spent the token that would have fetched another.

    Raises rather than swallowing: this runs from a terminal during install, where
    a failure someone can read and retry beats a server that quietly came up
    unclaimed.
    """
    answer = await client.enroll(token, agent_id)

    if answer.nats_creds:
        credentials.write(data_dir / CREDS_FILENAME, answer.nats_creds)
        log.info("Received NATS credentials, stored at %s", data_dir / CREDS_FILENAME)

    answer.state.save(data_dir)
    log.info("Agent %s enrolled with organization %s", agent_id, answer.state.org_id)
    return answer.state
