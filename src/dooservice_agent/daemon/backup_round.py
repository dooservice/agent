"""Every hour, every environment: its backups looked after.

Retention used to run only after a production environment's nightly backup succeeded.
A development environment never took one, so its pre-deploy backups were never let
go; a production one whose backups kept failing never retired anything either, and an
upload that failed was never tried again.

The round does three things, each on its own so one failing does not stop the rest:
send again what stayed on this disk in the last day, let go of what the policy no
longer keeps, and give back the disk taken by copies kept here for convenience when
the disk needs it. Once per round it also lets go of the backups and filestore files of
environments deleted more than a month ago. Hourly because a pre-deploy backup lives a day, or six hours in
development, and should not outlive that by much.
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable
import logging
from typing import Protocol
from uuid import UUID

from dooservice_db_agent import EnvironmentRepository
from dooservice_models import Backup, Environment, LifecycleState
from dooservice_sdk.backup.leftovers import LeftoverBackups
from dooservice_sdk.backup.upkeep import BackupUpkeep

log = logging.getLogger(__name__)


class Upkeeping(Protocol):
    async def retry_uploads(self, environment: Environment, project_name: str) -> int: ...

    def release_local_copies(self, environment: Environment, project_name: str, backups: list[Backup]) -> int: ...


class BackupRound:
    def __init__(
        self, sdk, env_locks: dict[UUID, asyncio.Lock], upkeep: Callable[..., Upkeeping] = BackupUpkeep
    ) -> None:
        self.sdk = sdk
        self.env_locks = env_locks
        self.upkeep = upkeep

    async def run(self) -> None:
        try:
            await LeftoverBackups(self.sdk.backups).retire()
        except Exception:
            log.exception("Backup round could not retire the backups of deleted environments")
        for environment in await EnvironmentRepository.list_all():
            if environment.lifecycle_state != LifecycleState.ACTIVE:
                continue
            lock = self.env_locks.setdefault(environment.id, asyncio.Lock())
            if lock.locked():
                continue
            async with lock:
                await self.tend(environment)

    async def tend(self, environment: Environment) -> None:
        try:
            project = await self.sdk.projects.get_by_id(environment.project_id)
        except Exception:
            log.warning("Backup round skipped env %s: its project is not here", environment.id)
            return
        backups = self.sdk.backups
        upkeep = self.upkeep(backups)
        sent = await self.attempt("upload retry", environment, upkeep.retry_uploads(environment, project.name))
        retired = await self.attempt("retention", environment, backups.apply_retention(environment.id, project.name))
        released = 0
        try:
            released = upkeep.release_local_copies(environment, project.name, await backups.list(environment.id))
        except Exception:
            log.exception("Backup round could not release local copies of env %s", environment.id)
        if sent or retired or released:
            log.info(
                "Backup round for env %s: %d sent again, %d retired, %d local copies released",
                environment.id,
                sent or 0,
                len(retired or []),
                released,
            )

    @staticmethod
    async def attempt(what: str, environment: Environment, step):
        try:
            return await step
        except Exception:
            log.exception("Backup round %s failed for env %s", what, environment.id)
            return None
