"""Getting a working NATS identity before trying to connect.

The orchestrator pushes a replacement every week, long before the 30-day expiry,
so this almost never fires. It exists for the agent that was powered off through
every window: its credentials have lapsed, NATS will refuse it, and NATS is also
the channel replacements arrive on. The only way out is to ask over HTTP.

The lapsed credential is what authenticates the request. The orchestrator signed
it, so it can verify it, and a signature does not care that the clock moved. The
private seed never leaves this machine — only the JWT half is sent.
"""

from __future__ import annotations

import base64
import json
import logging
import os
from pathlib import Path
import time

import httpx

log = logging.getLogger(__name__)

RENEW_PATH = "/api/v2/agents/credentials/renew"
RENEW_TIMEOUT_SECONDS = 30
# Ask a little before the deadline rather than exactly on it, so a slow clock or a
# long boot does not turn a renewable agent into a locked-out one.
RENEW_WITHIN_SECONDS = 24 * 3600


def read_jwt(creds_file: str) -> str | None:
    inside = False
    for line in creds_file.splitlines():
        if line.startswith("-----BEGIN NATS USER JWT"):
            inside = True
            continue
        if inside:
            if line.startswith("---"):
                break
            if line.strip():
                return line.strip()
    return None


def expires_at(jwt: str) -> int | None:
    """The `exp` claim, without verifying anything — the server does that."""
    try:
        body = jwt.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    except (IndexError, ValueError):
        return None
    expiry = claims.get("exp")
    return expiry if isinstance(expiry, int) else None


def needs_renewal(creds_file: str, now: int | None = None) -> bool:
    jwt = read_jwt(creds_file)
    if jwt is None:
        return False
    expiry = expires_at(jwt)
    if expiry is None:
        # No expiry to reason about. Let the server be the judge.
        return False
    return expiry - (now if now is not None else int(time.time())) < RENEW_WITHIN_SECONDS


async def refresh_if_needed(
    creds_path: Path,
    orchestrator_url: str,
    transport: httpx.AsyncBaseTransport | None = None,
) -> bool:
    """Replace the credentials file if it is spent. Never fatal.

    A failure here leaves whatever is on disk untouched: it may still have hours on
    it, and an agent that refuses to start is worse than one that tries and is turned
    away with a message someone can read.
    """
    if not creds_path.exists() or not orchestrator_url:
        return False
    current = creds_path.read_text()
    if not needs_renewal(current):
        return False

    jwt = read_jwt(current)
    if jwt is None:
        return False

    log.warning("NATS credentials are at or past expiry; asking the orchestrator for new ones")
    try:
        async with httpx.AsyncClient(timeout=RENEW_TIMEOUT_SECONDS, transport=transport) as client:
            response = await client.post(
                f"{orchestrator_url.rstrip('/')}{RENEW_PATH}", json={"credential": jwt}
            )
        response.raise_for_status()
        renewed = response.json()["creds"]
    except Exception as error:
        log.error("Could not renew NATS credentials: %s", error)
        return False

    write_private(creds_path, renewed)
    log.info("NATS credentials renewed")
    return True


def write_private(path: Path, contents: str) -> None:
    """Create private, write, then swap into place.

    Never briefly world-readable, and never briefly truncated: an agent
    interrupted mid-write would otherwise hold half a credentials file, which
    is an agent that cannot reconnect and cannot be reached to be fixed.
    """
    staged = path.with_name(f"{path.name}.new")
    descriptor = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(descriptor, "w") as handle:
            handle.write(contents)
            handle.flush()
            os.fsync(handle.fileno())
    except BaseException:
        staged.unlink(missing_ok=True)
        raise
    os.replace(staged, path)
