"""The platform's public key for Connect, asked of the orchestrator and written for every environment.

It is not a secret: anybody may read it, and only the orchestrator holds the private half.
Asked when the agent starts and every hour after, so a server installed or restored since
gets it, and so does an environment made since; Odoo reads it at its next start.
"""

from __future__ import annotations

import asyncio
import logging

import httpx

from dooservice_sdk.connect import ConnectConfiguration

from .constants import CONNECT_KEY_PATH, CONNECT_KEY_SECONDS, CONNECT_KEY_TIMEOUT_SECONDS

log = logging.getLogger(__name__)


class ConnectKey:
    def __init__(
        self,
        orchestrator_url: str,
        configuration: ConnectConfiguration,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.url = orchestrator_url.rstrip("/") + CONNECT_KEY_PATH if orchestrator_url else ""
        self.configuration = configuration
        self.transport = transport

    async def fetch(self) -> str:
        async with httpx.AsyncClient(timeout=CONNECT_KEY_TIMEOUT_SECONDS, transport=self.transport) as client:
            response = await client.get(self.url)
            response.raise_for_status()
            return str(response.json().get("public_key") or "")

    async def sync(self) -> int:
        """How many environments took the key now."""
        key = await self.fetch()
        return await self.configuration.write_all(key) if key else 0

    async def run(self) -> None:
        if not self.url:
            return
        while True:
            try:
                written = await self.sync()
                if written:
                    log.info("Connect: the platform's key is in %d more environments", written)
            except (httpx.HTTPError, ValueError, OSError):
                log.warning("Connect: the platform's key could not be read; asked again in an hour")
            await asyncio.sleep(CONNECT_KEY_SECONDS)
