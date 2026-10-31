"""This agent's NATS identity: a key of its own, and asking for the JWT for it.

The agent makes its own NATS key once and keeps the seed at `nats.seed`; what it shows
the orchestrator is the public half. An agent installed before this holds a key the
orchestrator made and sent it, so on its first start with this version it makes its own
and asks for a JWT for it, signing the request with the key it holds until then. From
then on no seed crosses the wire.

The orchestrator pushes a replacement every week, well before the 30-day expiry, so
asking is rare: when the identity is about to run out (an agent powered off through every
window cannot use NATS to ask, its credentials are what NATS refuses), and when it is not
yet for the agent's own key. Every request is signed with the seed of the key its JWT
names, which is what shows the one asking holds it. With the identity may come where to
reach NATS from now on, kept for the next connection.

What a `.creds` document looks like is not decided here — that belongs to
`dooservice_transport.credentials`, which the orchestrator writes them with.
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path
import time
from urllib.parse import urlparse

from dooservice_transport.credentials import CredentialsFile
from dooservice_transport.request_signature import RequestSignature
from dooservice_transport.user_key import UserKey
import httpx
import nkeys

from dooservice_sdk.nats_endpoint import NatsEndpoint

from .constants import RENEW_CHECK_SECONDS, RENEW_PATH, RENEW_TIMEOUT_SECONDS, RENEW_WITHIN_SECONDS

log = logging.getLogger(__name__)


class CredentialRenewal:
    """When this agent's NATS identity is replaced, and how it asks."""

    def __init__(
        self,
        creds_path: Path,
        seed_path: Path,
        url_path: Path,
        orchestrator_url: str,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self.creds_path = creds_path
        self.key = UserKey(seed_path)
        self.endpoint = NatsEndpoint(url_path)
        self.url = f"{orchestrator_url.rstrip('/')}{RENEW_PATH}" if orchestrator_url else ""
        self.transport = transport

    @staticmethod
    def needs_renewal(document: str, now: int | None = None) -> bool:
        """Whether it runs out within a day. Asked a little before the deadline rather than
        on it, so a slow clock or a long boot does not lock a renewable agent out."""
        jwt = CredentialsFile.read_jwt(document)
        if jwt is None:
            return False
        expiry = CredentialsFile.expires_at(jwt)
        if expiry is None:
            return False
        return expiry - (now if now is not None else int(time.time())) < RENEW_WITHIN_SECONDS

    def due(self, document: str) -> bool:
        return self.needs_renewal(document) or not self.key.holds(document)

    def request(self, current: str) -> tuple[bytes, dict[str, str]]:
        """The body and its headers: the JWT, this agent's own public key, and the proof of
        holding the seed the JWT names, as a signed moment and as a signed request."""
        body: dict[str, str] = {"credential": CredentialsFile.read_jwt(current) or "", "public_key": self.key.ensure()}
        try:
            proof = CredentialsFile.prove_possession(current, int(time.time()))
        except (ValueError, nkeys.NkeysError):
            proof = None
        if proof is not None:
            body |= {"nonce": proof[0], "signature": proof[1]}
        content = json.dumps(body).encode()
        headers = {"Content-Type": "application/json"}
        seed = CredentialsFile.read_seed(current)
        if seed is not None:
            headers |= RequestSignature.headers(seed, "POST", urlparse(self.url).path, content, int(time.time()))
        return content, headers

    def document_from(self, answer: dict) -> str:
        """The new `.creds`: the JWT with the seed kept here, or the whole document from an
        orchestrator that does not issue for an agent's own key yet."""
        if answer.get("jwt"):
            document = self.key.creds_for(answer["jwt"])
            return document if self.key.holds(document) else ""
        return str(answer.get("creds") or "")

    async def refresh_if_needed(self) -> bool:
        """Replace the credentials file if it is spent or not for this agent's key. Never fatal.

        A failure leaves whatever is on disk untouched: it may still have hours on it,
        and an agent that refuses to start is worse than one that tries and is turned
        away with a message someone can read.
        """
        if not self.creds_path.exists() or not self.url:
            return False
        try:
            current = self.creds_path.read_text()
            if CredentialsFile.read_jwt(current) is None or not self.due(current):
                return False
            content, headers = self.request(current)
        except OSError as unreadable:
            log.error("Could not read or make this agent's NATS key: %s", unreadable)
            return False

        log.info("Asking the orchestrator for a NATS identity for this agent's own key")
        try:
            async with httpx.AsyncClient(timeout=RENEW_TIMEOUT_SECONDS, transport=self.transport) as client:
                response = await client.post(self.url, content=content, headers=headers)
            response.raise_for_status()
            answer = response.json()
        except Exception as error:
            log.error("Could not renew NATS credentials: %s", error)
            return False

        document = self.document_from(answer)
        if not document:
            log.error("The orchestrator's answer held no credentials for this agent's key; kept the current ones")
            return False
        CredentialsFile.write(self.creds_path, document)
        if answer.get("nats_url") and self.endpoint.remember(answer["nats_url"]):
            log.info("NATS is reached at %s from the next connection", answer["nats_url"])
        log.info("NATS credentials renewed")
        return True

    async def keep_current(self) -> None:
        """Look again every hour: the pushed replacement is the usual way, this the backstop.
        A live connection takes the new file the next time it connects."""
        while True:
            await asyncio.sleep(RENEW_CHECK_SECONDS)
            await self.refresh_if_needed()
