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

import httpx
import msgspec

from .credentials import write_private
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


class AgentEnrollment:
    """The startup step: enroll once, remember it, and never block the daemon.

    A rejected or unreachable enrollment is logged and the agent starts anyway — it
    still connects and heartbeats, and the orchestrator holds it as `unclaimed` until
    someone enrolls it with a fresh token or staff claims it. Exiting instead would
    leave a server that cannot be reached to be fixed.
    """

    def __init__(
        self,
        orchestrator_url: str,
        token: str,
        data_dir: Path,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.client = EnrollmentClient(orchestrator_url, transport=transport)
        self.token = token
        self.data_dir = data_dir

    def already_enrolled(self, agent_id: str) -> EnrollmentState | None:
        state = EnrollmentState.load(self.data_dir)
        return state if state is not None and state.agent_id == agent_id else None

    async def run(self, agent_id: str) -> EnrollmentState | None:
        if not self.token:
            return None
        enrolled = self.already_enrolled(agent_id)
        if enrolled is not None:
            log.info("Agent %s already enrolled with organization %s", agent_id, enrolled.org_id)
            return enrolled
        try:
            answer = await self.client.enroll(self.token, agent_id)
        except Exception as error:
            log.error("Enrollment failed, starting unclaimed: %s", error)
            return None

        if answer.nats_creds:
            write_private(self.creds_path, answer.nats_creds)
            log.info("Received NATS credentials, stored at %s", self.creds_path)

        answer.state.save(self.data_dir)
        log.info("Agent %s enrolled with organization %s", agent_id, answer.state.org_id)
        return answer.state

    @property
    def creds_path(self) -> Path:
        return self.data_dir / "nats.creds"
