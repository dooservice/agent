"""What this agent is in the middle of: the jobs it runs, the backups the scheduler took,
and a platform round, which may be swapping a shared container."""

from __future__ import annotations

import logging

from dooservice_sdk.jobs.dispatcher import WorkflowDispatcher

from ..updates import BusyReport
from .platform import PlatformWatcher
from .scheduler import BackupScheduler

log = logging.getLogger(__name__)


class WorkInProgress:
    def __init__(self, dispatcher: WorkflowDispatcher, scheduler: BackupScheduler, platform: PlatformWatcher) -> None:
        self.dispatcher = dispatcher
        self.scheduler = scheduler
        self.platform = platform

    def jobs(self) -> list[str]:
        return list(self.dispatcher.running)

    def work(self) -> list[str]:
        work = list(self.dispatcher.running.values())
        work += ["scheduled backup"] * len(self.scheduler.running_tasks)
        if self.platform.lock.locked():
            work.append("platform update")
        return work

    def report(self) -> None:
        """Tell the updater, which waits for this to be empty before restarting the agent."""
        try:
            BusyReport.write(self.work())
        except OSError:
            log.warning("Could not write the busy report the updater reads", exc_info=True)
