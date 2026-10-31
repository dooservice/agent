"""The address the orchestrator gave is tried first, and a wrong one costs a while, not the server."""

from __future__ import annotations

import asyncio

from dooservice_agent.daemon.nats_addresses import NatsAddresses


class Transport:
    def __init__(self, answering: str) -> None:
        self.answering = answering
        self.nats_url = ""
        self.tried: list[str] = []

    async def connect(self) -> None:
        self.tried.append(self.nats_url)
        if self.nats_url != self.answering:
            await asyncio.sleep(3600)


async def test_the_given_address_is_used_when_it_answers() -> None:
    transport = Transport(answering="tls://nats.example:4443")

    await NatsAddresses("nats://nats.example:4222", "tls://nats.example:4443").connect(transport, 1)  # type: ignore[arg-type]

    assert transport.tried == ["tls://nats.example:4443"]


async def test_the_configured_address_is_used_when_the_given_one_does_not_answer() -> None:
    transport = Transport(answering="nats://nats.example:4222")

    await NatsAddresses("nats://nats.example:4222", "tls://nats.example:4443").connect(transport, 0.05)  # type: ignore[arg-type]

    assert transport.tried == ["tls://nats.example:4443", "nats://nats.example:4222"]
    assert transport.nats_url == "nats://nats.example:4222"
