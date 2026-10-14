"""Finding the address the platform should point DNS records at.

The orchestrator creates the records now, and it cannot see this machine's address
from where it sits — a NAT, a floating IP or a provider's private network all make
the socket's remote address the wrong answer. So the agent reports it, on the same
heartbeat it already sends.

Asking an outside service is what makes this correct rather than convenient: the
address on the interface is frequently private, and a private address written into
a public zone is a hostname that resolves to nothing anyone can reach. An operator
who knows better can set `server_ip` in the config and skip all of it.
"""

from __future__ import annotations

import logging

import httpx

log = logging.getLogger(__name__)

PUBLIC_IP_SERVICES = ("https://api.ipify.org", "https://ifconfig.me/ip")
DETECT_TIMEOUT_SECONDS = 5


class ServerAddress:
    """The address this server answers on."""

    @staticmethod
    async def detect_public_ip() -> str:
        """The public address, or empty if nothing answered.

        Empty is not fatal anywhere: the orchestrator skips creating a record it has no
        target for, and tries again on the next heartbeat that carries one. An agent that
        refused to start because a lookup service was down would be the worse failure.
        """
        async with httpx.AsyncClient(timeout=DETECT_TIMEOUT_SECONDS) as client:
            for service in PUBLIC_IP_SERVICES:
                try:
                    response = await client.get(service)
                    response.raise_for_status()
                except httpx.HTTPError as error:
                    log.warning("Could not read this server's address from %s: %s", service, error)
                    continue
                return response.text.strip()
        log.error("Could not determine this server's public address; DNS records will wait for the next heartbeat")
        return ""

    @staticmethod
    async def resolve_server_ip(configured: str) -> str:
        """What the heartbeat carries. A configured value is taken as given."""
        return configured or await ServerAddress.detect_public_ip()
