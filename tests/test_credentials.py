"""Asking for a new identity when the current one has run out.

This is the agent's last way back. Renewals normally arrive over NATS weeks ahead
of expiry; by the time this fires, NATS is already refusing the agent, so a failure
here has to leave the machine no worse off than it was.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
import stat
import time

import httpx
import pytest

from dooservice_agent.credentials import (
    RENEW_WITHIN_SECONDS,
    expires_at,
    needs_renewal,
    read_jwt,
    refresh_if_needed,
)


def jwt_expiring_at(expiry: int) -> str:
    body = base64.urlsafe_b64encode(json.dumps({"exp": expiry}).encode()).decode().rstrip("=")
    return f"header.{body}.signature"


def creds_file(jwt: str) -> str:
    return (
        "-----BEGIN NATS USER JWT-----\n"
        f"{jwt}\n"
        "------END NATS USER JWT------\n\n"
        "-----BEGIN USER NKEY SEED-----\n"
        "SUAAAAAAAAAA\n"
        "------END USER NKEY SEED------\n"
    )


def test_the_jwt_is_read_without_the_seed() -> None:
    jwt = jwt_expiring_at(0)

    assert read_jwt(creds_file(jwt)) == jwt


def test_a_file_with_no_jwt_reads_as_nothing() -> None:
    assert read_jwt("-----BEGIN USER NKEY SEED-----\nSU\n") is None


def test_the_expiry_is_read_from_the_claim() -> None:
    assert expires_at(jwt_expiring_at(1234)) == 1234


@pytest.mark.parametrize("garbage", ["", "nonsense", "a.!!.c"])
def test_an_unreadable_expiry_is_no_expiry(garbage: str) -> None:
    assert expires_at(garbage) is None


def test_a_fresh_credential_is_left_alone() -> None:
    healthy = creds_file(jwt_expiring_at(int(time.time()) + 20 * 24 * 3600))

    assert not needs_renewal(healthy)


def test_a_credential_near_its_end_is_renewed_early() -> None:
    """Asked for before the deadline, so a slow clock does not lock the agent out."""
    nearly = creds_file(jwt_expiring_at(int(time.time()) + RENEW_WITHIN_SECONDS - 60))

    assert needs_renewal(nearly)


def test_an_expired_credential_is_renewed() -> None:
    assert needs_renewal(creds_file(jwt_expiring_at(int(time.time()) - 1)))


def test_a_credential_without_an_expiry_is_left_for_the_server_to_judge() -> None:
    body = base64.urlsafe_b64encode(json.dumps({"sub": "U1"}).encode()).decode().rstrip("=")
    assert not needs_renewal(creds_file(f"h.{body}.s"))


async def test_a_spent_credential_is_replaced_on_disk(tmp_path: Path) -> None:
    path = tmp_path / "nats.creds"
    path.write_text(creds_file(jwt_expiring_at(int(time.time()) - 1)))
    replacement = creds_file(jwt_expiring_at(int(time.time()) + 30 * 24 * 3600))

    async def handler(request: httpx.Request) -> httpx.Response:
        assert json.loads(request.content)["credential"].startswith("header.")
        return httpx.Response(200, json={"creds": replacement})

    renewed = await refresh_if_needed(
        path, "https://api.example", transport=httpx.MockTransport(handler)
    )

    assert renewed
    assert path.read_text() == replacement
    assert stat.S_IMODE(path.stat().st_mode) == 0o600


async def test_only_the_jwt_half_is_ever_sent(tmp_path: Path) -> None:
    """The private seed has no reason to leave the machine."""
    path = tmp_path / "nats.creds"
    path.write_text(creds_file(jwt_expiring_at(int(time.time()) - 1)))
    sent: dict = {}

    async def handler(request: httpx.Request) -> httpx.Response:
        sent.update(json.loads(request.content))
        return httpx.Response(200, json={"creds": creds_file(jwt_expiring_at(9999999999))})

    await refresh_if_needed(path, "https://api.example", transport=httpx.MockTransport(handler))

    assert "NKEY SEED" not in sent["credential"]
    assert "SUAAAAAAAAAA" not in sent["credential"]


async def test_a_refused_renewal_leaves_the_old_file_untouched(tmp_path: Path) -> None:
    """It may still have hours on it, and a half-written file has none."""
    path = tmp_path / "nats.creds"
    original = creds_file(jwt_expiring_at(int(time.time()) - 1))
    path.write_text(original)

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"detail": "not entitled"})

    renewed = await refresh_if_needed(
        path, "https://api.example", transport=httpx.MockTransport(handler)
    )

    assert not renewed
    assert path.read_text() == original


async def test_an_unreachable_orchestrator_is_not_fatal(tmp_path: Path) -> None:
    path = tmp_path / "nats.creds"
    path.write_text(creds_file(jwt_expiring_at(int(time.time()) - 1)))

    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route")

    assert not await refresh_if_needed(
        path, "https://api.example", transport=httpx.MockTransport(handler)
    )


async def test_nothing_happens_without_a_credentials_file(tmp_path: Path) -> None:
    assert not await refresh_if_needed(tmp_path / "absent.creds", "https://api.example")


async def test_nothing_happens_without_an_orchestrator_url(tmp_path: Path) -> None:
    path = tmp_path / "nats.creds"
    path.write_text(creds_file(jwt_expiring_at(int(time.time()) - 1)))

    assert not await refresh_if_needed(path, "")
