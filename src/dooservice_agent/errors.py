from __future__ import annotations


class AgentError(Exception):
    pass


class EnrollmentError(AgentError):
    pass


class EnrollmentRejectedError(EnrollmentError):
    """The orchestrator refused the token. Unknown, expired and already-spent tokens
    are answered identically by design, so the reason is whatever it chose to say."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"Enrollment rejected by the orchestrator: {reason}")


class AgentAlreadyOwnedError(EnrollmentError):
    def __init__(self, agent_id: str) -> None:
        super().__init__(
            f"Agent '{agent_id}' already belongs to another organization. "
            f"Set a unique agent_id in agent.toml, or have the current owner release it."
        )


class OrchestratorUnreachableError(EnrollmentError):
    def __init__(self, url: str, reason: str) -> None:
        super().__init__(f"Could not reach the orchestrator at {url}: {reason}")


class OrchestratorUrlMissingError(EnrollmentError):
    def __init__(self) -> None:
        super().__init__("orchestrator_url is required in agent.toml to enroll")


class AgentBusyError(AgentError):
    """The agent was still running jobs when the wait for it to be idle ran out."""

    def __init__(self, work: list[str]) -> None:
        self.work = work
        super().__init__(f"the agent is busy with {', '.join(work)}")


class UpdateFailedError(AgentError):
    """An update that was not installed, or was rolled back."""

    def __init__(self, reason: str) -> None:
        super().__init__(f"Update failed: {reason}")
