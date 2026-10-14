"""The platform round runs within the hour, and as the maintenance window opens."""

from __future__ import annotations

from datetime import UTC, datetime

from dooservice_transport.protocol.update_schedule import UpdateSchedule, UpdateWindow

from dooservice_agent.daemon.constants import WINDOW_OPENING_MARGIN_SECONDS
from dooservice_agent.daemon.next_round import NextRound
from dooservice_models.constants import PLATFORM_CHECK_SECONDS

EVENINGS = UpdateSchedule(timezone="America/Lima", maintenance_window=UpdateWindow(19, 10))


def test_a_window_opening_within_the_hour_brings_the_round_forward() -> None:
    eight_minutes_before = datetime(2026, 10, 9, 23, 52, tzinfo=UTC)
    assert NextRound(EVENINGS).seconds(eight_minutes_before) == 8 * 60 + WINDOW_OPENING_MARGIN_SECONDS


def test_a_window_far_off_leaves_the_hourly_round() -> None:
    noon_in_lima = datetime(2026, 10, 9, 17, 0, tzinfo=UTC)
    assert NextRound(EVENINGS).seconds(noon_in_lima) == PLATFORM_CHECK_SECONDS


def test_inside_the_window_the_next_opening_is_tomorrow() -> None:
    just_opened = datetime(2026, 10, 10, 0, 1, tzinfo=UTC)
    assert NextRound(EVENINGS).until_opening(just_opened) == 24 * 3600 - 60 + WINDOW_OPENING_MARGIN_SECONDS
