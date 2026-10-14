from __future__ import annotations

from dooservice_sdk import DooServiceSDK

from ..config import AgentConfig


class SdkContext:
    """The SDK a command works with."""

    @staticmethod
    def open_sdk() -> DooServiceSDK:
        return DooServiceSDK(AgentConfig.load().sdk)
