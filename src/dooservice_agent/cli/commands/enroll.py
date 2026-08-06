"""enroll command — claims this server for an organization."""

from __future__ import annotations

import asyncio
from pathlib import Path
import sys

import cyclopts

from ...config import AgentConfig
from ...enrollment import EnrollmentClient, EnrollmentState
from ...errors import EnrollmentError
from ..errors import ExitCode
from ..output import output

app = cyclopts.App(name="enroll", help="Claim this server for an organization")


@app.default
def enroll(*, token: str = "", config: Path | None = None, force: bool = False) -> None:
    """Exchange a one-time enrollment token for ownership of this agent.

    Issue the token in the dashboard, under the organization that owns this server.
    Without --token the one in agent.toml is used.

    Args:
        token: The enrollment token. Falls back to `enrollment_token` in agent.toml.
        config: Path to the agent.toml config file.
        force: Enroll again even if this server is already enrolled.
    """
    settings = AgentConfig.load(config)
    agent_id = settings.resolve_agent_id()
    enrollment_token = token or settings.enrollment_token

    if not enrollment_token:
        output.error("No token given. Pass --token or set enrollment_token in agent.toml.")
        sys.exit(ExitCode.USAGE_ERROR)

    existing = EnrollmentState.load(settings.sdk.data_dir)
    if existing is not None and existing.agent_id == agent_id and not force:
        output.warn(f"Agent '{agent_id}' is already enrolled with organization {existing.org_id}.")
        output.info("  Pass --force to enroll again with a new token.")
        return

    client = EnrollmentClient(settings.orchestrator_url)
    try:
        with output.status(f"Enrolling '{agent_id}'..."):
            state = asyncio.run(client.enroll(enrollment_token, agent_id))
    except EnrollmentError as error:
        output.error(str(error))
        sys.exit(ExitCode.GENERAL_ERROR)

    state.save(settings.sdk.data_dir)
    output.success(f"Agent '{agent_id}' enrolled with organization {state.org_id}.")
    output.info("  Restart the daemon to pick it up: dooservice-agent agent restart")
