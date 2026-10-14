"""When this agent decides its identity needs replacing, and how it asks.

The format itself is core's — `dooservice_transport.credentials` owns it and
tests it. What is asserted here is the policy: renew early rather than exactly on
time, and never let a failed attempt take the agent down with it.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
import stat
import time

from dooservice_transport.credentials import CredentialsFile
import httpx
import nkeys

from dooservice_agent.constants import RENEW_WITHIN_SECONDS
from dooservice_agent.credentials import CredentialRenewal

SEED = "SUAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"


def document_expiring_at(expiry: int) -> str:
    body = base64.urlsafe_b64encode(json.dumps({"exp": expiry}).encode()).decode().rstrip("=")
    return CredentialsFile.render(f"header.{body}.signature", SEED)


def test_a_fresh_credential_is_left_alone() -> None:
    assert not CredentialRenewal.needs_renewal(document_expiring_at(int(time.time()) + 20 * 24 * 3600))


def test_one_near_its_end_is_renewed_early() -> None:
    """Asked for before the deadline, so a slow clock does not lock the agent out."""
    assert CredentialRenewal.needs_renewal(document_expiring_at(int(time.time()) + RENEW_WITHIN_SECONDS - 60))


def test_an_expired_one_is_renewed() -> None:
    assert CredentialRenewal.needs_renewal(document_expiring_at(int(time.time()) - 1))


def test_one_without_an_expiry_is_left_for_the_server_to_judge() -> None:
    body = base64.urlsafe_b64encode(json.dumps({"sub": "U1"}).encode()).decode().rstrip("=")
    assert not CredentialRenewal.needs_renewal(CredentialsFile.render(f"h.{body}.s", SEED))


async def test_a_spent_credential_is_replaced_on_disk(tmp_path: Path) -> None:
    path = tmp_path / "nats.creds"
    path.write_text(document_expiring_at(int(time.time()) - 1))
    replacement = document_expiring_at(int(time.time()) + 30 * 24 * 3600)

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"creds": replacement})

    renewed = await CredentialRenewal.refresh_if_needed(
        path, "https://api.example", transport=httpx.MockTransport(handler)
    )

    assert renewed
    assert path.read_text() == replacement
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


async def test_only_the_jwt_half_is_ever_sent(tmp_path: Path) -> None:
    """The seed has no reason to leave the machine."""
    path = tmp_path / "nats.creds"
    path.write_text(document_expiring_at(int(time.time()) - 1))
    sent: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        sent.update(json.loads(request.content))
        return httpx.Response(200, json={"creds": document_expiring_at(9999999999)})

    await CredentialRenewal.refresh_if_needed(path, "https://api.example", transport=httpx.MockTransport(handler))

    assert SEED not in sent["credential"]
    assert "NKEY SEED" not in sent["credential"]


async def test_a_refused_renewal_leaves_the_old_one_untouched(tmp_path: Path) -> None:
    """It may still have hours on it; a half-written file has none."""
    path = tmp_path / "nats.creds"
    original = document_expiring_at(int(time.time()) - 1)
    path.write_text(original)

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"detail": "not entitled"})

    assert not await CredentialRenewal.refresh_if_needed(
        path, "https://api.example", transport=httpx.MockTransport(handler)
    )
    assert path.read_text() == original


async def test_an_unreachable_orchestrator_is_not_fatal(tmp_path: Path) -> None:
    path = tmp_path / "nats.creds"
    path.write_text(document_expiring_at(int(time.time()) - 1))

    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route")

    assert not await CredentialRenewal.refresh_if_needed(
        path, "https://api.example", transport=httpx.MockTransport(handler)
    )


async def test_nothing_happens_without_a_credentials_file(tmp_path: Path) -> None:
    assert not await CredentialRenewal.refresh_if_needed(tmp_path / "absent.creds", "https://api.example")


async def test_nothing_happens_without_an_orchestrator_url(tmp_path: Path) -> None:
    path = tmp_path / "nats.creds"
    path.write_text(document_expiring_at(int(time.time()) - 1))

    assert not await CredentialRenewal.refresh_if_needed(path, "")


async def test_a_renewal_proves_it_holds_the_seed(tmp_path: Path) -> None:
    """The JWT alone is public; the moment signed with the seed is what proves the agent."""
    user = nkeys.from_seed(b"SUAMLK2ZNL35WSMW37E7UD4VZ7ELPKW7DHC3BWBSD2GCZ7IUQQXZIORRBU")
    body = (
        base64.urlsafe_b64encode(json.dumps({"exp": int(time.time()) - 1, "sub": user.public_key.decode()}).encode())
        .decode()
        .rstrip("=")
    )
    jwt = f"header.{body}.signature"
    path = tmp_path / "nats.creds"
    path.write_text(CredentialsFile.render(jwt, user.seed.decode()))
    sent: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        sent.update(json.loads(request.content))
        return httpx.Response(200, json={"creds": document_expiring_at(int(time.time()) + 30 * 24 * 3600)})

    await CredentialRenewal.refresh_if_needed(path, "https://api.example", transport=httpx.MockTransport(handler))

    assert sent["credential"] == jwt
    assert CredentialsFile.possession_holds(jwt, sent["nonce"], sent["signature"])
