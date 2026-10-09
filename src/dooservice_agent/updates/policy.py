"""When this server takes a new release on its own."""

from __future__ import annotations

import msgspec


class UpdatePolicy(msgspec.Struct, frozen=True):
    """`automatic` off leaves only the updates the platform makes mandatory. The window
    is in the server's local time, start included and end excluded, and may wrap past
    midnight; an urgent release does not wait for it.
    """

    automatic: bool = True
    window_start_hour: int = 2
    window_end_hour: int = 5

    def in_window(self, hour: int) -> bool:
        if self.window_start_hour <= self.window_end_hour:
            return self.window_start_hour <= hour < self.window_end_hour
        return hour >= self.window_start_hour or hour < self.window_end_hour


class UpdateDecision(msgspec.Struct, frozen=True):
    install: bool
    reason: str
