"""When the platform round runs next: within the hour, and as the maintenance window opens.

The round reads the manifest every hour from whenever the agent started, so a window that
opens between two rounds would wait up to an hour for the next one. The round is brought
forward to the opening instead, a little after it so the hour already reads as inside.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from dooservice_transport.protocol.update_schedule import UpdateSchedule

from dooservice_models.constants import PLATFORM_CHECK_SECONDS

from .constants import WINDOW_OPENING_MARGIN_SECONDS


class NextRound:
    def __init__(self, schedule: UpdateSchedule) -> None:
        self.schedule = schedule

    def seconds(self, now: datetime | None = None) -> float:
        return min(float(PLATFORM_CHECK_SECONDS), self.until_opening(now))

    def until_opening(self, now: datetime | None = None) -> float:
        moment = now or datetime.now().astimezone()
        if self.schedule.timezone:
            moment = moment.astimezone(ZoneInfo(self.schedule.timezone))
        opening = moment.replace(hour=self.schedule.maintenance_window.start_hour, minute=0, second=0, microsecond=0)
        opening += timedelta(seconds=WINDOW_OPENING_MARGIN_SECONDS)
        if opening <= moment:
            opening += timedelta(days=1)
        return (opening - moment).total_seconds()
