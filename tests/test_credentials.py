"""When this agent asks for its identity, what it sends, and what it keeps.

The format itself is core's — `dooservice_transport.credentials` owns it and
tests it. What is asserted here is the policy: renew early rather than exactly on
time, move to a key of its own, send no seed, and never let a failed attempt take
the agent down with it.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
import stat
import time

from dooservice_transport.constants import SIGNATURE_HEADER, SIGNED_AT_HEADER
from dooservice_transport.credentials import CredentialsFile
from dooservice_transport.request_signature import RequestSignature
from dooservice_transport.user_key import UserKey
import httpx

from dooservice_agent.constants import RENEW_PATH, RENEW_WITHIN_SECONDS
from dooservice_agent.credentials import CredentialRenewal

ORCHESTRATOR = "https://api.example"


class Jwt:
    """An unsigned JWT: the agent only reads which key it is for and when it runs out."""

    @staticmethod
    def of(**claims: object) -> str:
        body = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
        return f"e30.{body}.sig"


def renewal(tmp_path: Path, handler=None) -> CredentialRenewal:
    transport = httpx.MockTransport(handler) if handler is not None else None
    return CredentialRenewal(
        tmp_path / "nats.creds", tmp_path / "nats.seed", tmp_path / "nats.url", ORCHESTRATOR, transport
    )


def own_document(tmp_path: Path, expires_at: int) -> str:
    key = UserKey(tmp_path / "nats.seed")
    return key.creds_for(Jwt.of(sub=key.ensure(), exp=expires_at))


def orchestrators_document(tmp_path: Path, expires_at: int) -> str:
    """What an agent installed before this holds: a key the orchestrator made."""
    other = UserKey(tmp_path / "orchestrator-made.seed")
    return other.creds_for(Jwt.of(sub=other.ensure(), exp=expires_at))


def test_a_fresh_credential_for_its_own_key_is_left_alone(tmp_path: Path) -> None:
    assert not renewal(tmp_path).due(own_document(tmp_path, int(time.time()) + 20 * 24 * 3600))


def test_one_near_its_end_is_renewed_early(tmp_path: Path) -> None:
    """Asked for before the deadline, so a slow clock does not lock the agent out."""
    assert renewal(tmp_path).due(own_document(tmp_path, int(time.time()) + RENEW_WITHIN_SECONDS - 60))


def test_one_for_a_key_the_orchestrator_made_is_replaced_by_its_own(tmp_path: Path) -> None:
    assert renewal(tmp_path).due(orchestrators_document(tmp_path, int(time.time()) + 20 * 24 * 3600))


async def test_moving_to_its_own_key_sends_the_public_half_signed_by_the_key_it_held(tmp_path: Path) -> None:
    current = orchestrators_document(tmp_path, int(time.time()) + 20 * 24 * 3600)
    (tmp_path / "nats.creds").write_text(current)
    sent: list[httpx.Request] = []

    async def handler(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        public_key = json.loads(request.content)["public_key"]
        return httpx.Response(
            200, json={"jwt": Jwt.of(sub=public_key, exp=9999999999), "nats_url": "tls://nats.example:4443"}
        )

    assert await renewal(tmp_path, handler).refresh_if_needed()

    body = json.loads(sent[0].content)
    old_jwt = CredentialsFile.read_jwt(current) or ""
    own = UserKey(tmp_path / "nats.seed")
    assert body["public_key"] == own.public_key()
    assert CredentialsFile.possession_holds(old_jwt, body["nonce"], body["signature"])
    assert RequestSignature.verifies(
        CredentialsFile.claims_of(old_jwt)["sub"],
        "POST",
        RENEW_PATH,
        sent[0].headers[SIGNED_AT_HEADER],
        sent[0].headers[SIGNATURE_HEADER],
        sent[0].content,
        int(time.time()),
    )
    assert "NKEY SEED" not in sent[0].content.decode()
    assert own.holds((tmp_path / "nats.creds").read_text())
    assert stat.S_IMODE((tmp_path / "nats.creds").stat().st_mode) == 0o600
    assert (tmp_path / "nats.url").read_text().strip() == "tls://nats.example:4443"


async def test_a_jwt_for_another_key_is_not_written(tmp_path: Path) -> None:
    original = orchestrators_document(tmp_path, int(time.time()) - 1)
    (tmp_path / "nats.creds").write_text(original)

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"jwt": Jwt.of(sub="USOMEONEELSE", exp=9999999999)})

    assert not await renewal(tmp_path, handler).refresh_if_needed()
    assert (tmp_path / "nats.creds").read_text() == original


async def test_a_refused_renewal_leaves_the_old_one_untouched(tmp_path: Path) -> None:
    """It may still have hours on it; a half-written file has none."""
    original = own_document(tmp_path, int(time.time()) - 1)
    (tmp_path / "nats.creds").write_text(original)

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(403, json={"detail": "not entitled"})

    assert not await renewal(tmp_path, handler).refresh_if_needed()
    assert (tmp_path / "nats.creds").read_text() == original


async def test_an_unreachable_orchestrator_is_not_fatal(tmp_path: Path) -> None:
    (tmp_path / "nats.creds").write_text(own_document(tmp_path, int(time.time()) - 1))

    async def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route")

    assert not await renewal(tmp_path, handler).refresh_if_needed()


async def test_nothing_happens_without_a_credentials_file(tmp_path: Path) -> None:
    assert not await renewal(tmp_path).refresh_if_needed()


async def test_nothing_happens_without_an_orchestrator_url(tmp_path: Path) -> None:
    (tmp_path / "nats.creds").write_text(own_document(tmp_path, int(time.time()) - 1))
    lost = CredentialRenewal(tmp_path / "nats.creds", tmp_path / "nats.seed", tmp_path / "nats.url", "")

    assert not await lost.refresh_if_needed()
