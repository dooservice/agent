"""Which address this agent reaches NATS at: the one the orchestrator gave, then its own.

The orchestrator says where NATS is with every identity it hands over, so the platform can
move its bus (from plain text on 4222 to TLS through its proxy) without anybody logging
into a server. That address is tried first, for a while; if it does not answer, the agent
connects at the one in agent.toml, as it always has, and keeps trying that one for ever.
A wrong address handed out by mistake costs a server twenty seconds, not its connection.
"""

from __future__ import annotations

import asyncio
import logging

from dooservice_transport.agent import AgentTransport
import nats.errors

from ..constants import TOLD_URL_CONNECT_SECONDS

log = logging.getLogger(__name__)


class NatsAddresses:
    def __init__(self, configured: str, told: str) -> None:
        self.configured = configured
        self.told = told

    def first(self) -> str:
        """The orchestrator's address when it gave one other than the configured one."""
        return self.told if self.told and self.told != self.configured else ""

    async def connect(self, transport: AgentTransport, wait_seconds: float = TOLD_URL_CONNECT_SECONDS) -> None:
        told = self.first()
        if told:
            transport.nats_url = told
            try:
                await asyncio.wait_for(transport.connect(), wait_seconds)
            except (TimeoutError, OSError, nats.errors.Error) as failure:
                log.warning("NATS did not answer at %s (%s); connecting at %s", told, failure, self.configured)
            else:
                log.info("Connected to NATS at %s, the address the orchestrator gave", told)
                return
        transport.nats_url = self.configured
        await transport.connect()
