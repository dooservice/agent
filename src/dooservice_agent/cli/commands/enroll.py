"""enroll command — claims this server for an organization."""

from __future__ import annotations

import asyncio
from pathlib import Path
import sys

import cyclopts

from ...config import AgentConfig
from ...enrollment import EnrollmentClient, EnrollmentState, claim
from ...errors import EnrollmentError
from ..errors import ExitCode
from ..output import output

app = cyclopts.App(name="enroll", help="Claim this server for an organization")


@app.default
def enroll(
    *,
    token: str = "",
    orchestrator: str = "",
    config: Path | None = None,
    force: bool = False,
) -> None:
    """Exchange a one-time enrollment token for ownership of this agent.

    Issue the token in the dashboard, under the organization that owns this server.
    The installer does this for you; run it by hand to claim a server later.

    Args:
        token: The enrollment token. It is spent here and never stored.
        orchestrator: Where to reach the orchestrator. Overrides the config file,
            and lets a server be claimed before it has one — which is what the
            installer does, so a bad token fails in seconds instead of after a
            questionnaire.
        config: Path to the agent.toml config file.
        force: Enroll again even if this server is already enrolled.
    """
    settings = AgentConfig.load(config)
    agent_id = settings.resolve_agent_id()
    orchestrator_url = orchestrator or settings.orchestrator_url

    if not token:
        output.error("No token given. Pass --token with a token issued in the dashboard.")
        sys.exit(ExitCode.USAGE_ERROR)

    existing = EnrollmentState.load(settings.sdk.data_dir)
    if existing is not None and existing.agent_id == agent_id and not force:
        output.warn(f"Agent '{agent_id}' is already enrolled with organization {existing.org_id}.")
        output.info("  Pass --force to enroll again with a new token.")
        return

    client = EnrollmentClient(orchestrator_url)
    try:
        with output.status(f"Enrolling '{agent_id}'..."):
            state = asyncio.run(claim(client, token, agent_id, settings.sdk.data_dir))
    except EnrollmentError as error:
        output.error(str(error))
        sys.exit(ExitCode.GENERAL_ERROR)

    output.success(f"Agent '{agent_id}' enrolled with organization {state.org_id}.")
    output.info(f"  NATS credentials stored at {settings.sdk.nats_creds_path}")
    output.info("  Restart the daemon to pick it up: dooservice-agent agent restart")
