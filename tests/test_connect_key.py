"""The platform's key for Connect is asked of the orchestrator and written for every environment."""

from __future__ import annotations

from pathlib import Path

import httpx

from dooservice_agent.daemon.connect_key import ConnectKey
from dooservice_sdk.connect import ConnectConfiguration

KEY = "q3Vx0n7cZK2pX9tY8wLbV1mR4sJfH6dG0aEuCiOkNlU="


class Written(ConnectConfiguration):
    def __init__(self) -> None:
        super().__init__(Path("/nowhere"))
        self.keys: list[str] = []

    async def write_all(self, key: str) -> int:
        self.keys.append(key)
        return 3


class Orchestrator:
    def __init__(self, answer: dict) -> None:
        self.answer = answer
        self.asked: list[str] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.asked.append(str(request.url))
        return httpx.Response(200, json=self.answer)

    @property
    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handle)


async def test_the_key_is_asked_of_the_orchestrator_and_written() -> None:
    orchestrator, written = Orchestrator({"public_key": KEY}), Written()

    count = await ConnectKey("https://api.dooservice.sh/", written, orchestrator.transport).sync()

    assert orchestrator.asked == ["https://api.dooservice.sh/api/v2/connect/public-key"]
    assert (written.keys, count) == ([KEY], 3)


async def test_without_a_key_nothing_is_written() -> None:
    orchestrator, written = Orchestrator({}), Written()

    assert await ConnectKey("https://api.dooservice.sh", written, orchestrator.transport).sync() == 0
    assert written.keys == []
