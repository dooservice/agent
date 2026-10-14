"""When to ask for a new NATS identity, and asking for it.

The orchestrator pushes a replacement every week, long before the 30-day expiry,
so this almost never fires. It exists for the agent that was powered off through
every window: its credentials have lapsed, NATS refuses it, and NATS is also the
channel replacements arrive on. The only way out is to ask over HTTP.

The lapsed credential is what authenticates the request. The orchestrator signed
it, so it can verify it, and a signature does not care that the clock moved. Only
the JWT half is sent; the seed has no reason to leave this machine.

What a `.creds` document looks like is not decided here — that belongs to
`dooservice_transport.credentials`, which the orchestrator writes them with.
"""

from __future__ import annotations

import logging
from pathlib import Path
import time

from dooservice_transport.credentials import CredentialsFile
import httpx
import nkeys

log = logging.getLogger(__name__)

RENEW_PATH = "/api/v2/agents/credentials/renew"
RENEW_TIMEOUT_SECONDS = 30
# Ask a little before the deadline rather than exactly on it, so a slow clock or a
# long boot does not turn a renewable agent into a locked-out one.
RENEW_WITHIN_SECONDS = 24 * 3600


class CredentialRenewal:
    """When this agent's NATS identity is replaced, and how it asks."""

    @staticmethod
    def needs_renewal(document: str, now: int | None = None) -> bool:
        jwt = CredentialsFile.read_jwt(document)
        if jwt is None:
            return False
        expiry = CredentialsFile.expires_at(jwt)
        if expiry is None:
            # Nothing to reason about. Let the server be the judge.
            return False
        return expiry - (now if now is not None else int(time.time())) < RENEW_WITHIN_SECONDS

    @staticmethod
    async def refresh_if_needed(
        creds_path: Path,
        orchestrator_url: str,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> bool:
        """Replace the credentials file if it is spent. Never fatal.

        A failure leaves whatever is on disk untouched: it may still have hours on it,
        and an agent that refuses to start is worse than one that tries and is turned
        away with a message someone can read.
        """
        if not creds_path.exists() or not orchestrator_url:
            return False
        current = creds_path.read_text()
        if not CredentialRenewal.needs_renewal(current):
            return False

        jwt = CredentialsFile.read_jwt(current)
        if jwt is None:
            return False
        try:
            proof = CredentialsFile.prove_possession(current, int(time.time()))
        except (ValueError, nkeys.NkeysError):
            proof = None
        request = {"credential": jwt}
        if proof is not None:
            request |= {"nonce": proof[0], "signature": proof[1]}

        log.warning("NATS credentials are at or past expiry; asking the orchestrator for new ones")
        try:
            async with httpx.AsyncClient(timeout=RENEW_TIMEOUT_SECONDS, transport=transport) as client:
                response = await client.post(f"{orchestrator_url.rstrip('/')}{RENEW_PATH}", json=request)
            response.raise_for_status()
            renewed = response.json()["creds"]
        except Exception as error:
            log.error("Could not renew NATS credentials: %s", error)
            return False

        CredentialsFile.write(creds_path, renewed)
        log.info("NATS credentials renewed")
        return True
