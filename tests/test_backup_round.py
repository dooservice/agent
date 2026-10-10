"""The hourly round reaches every active environment, and one failing step does not
stop the others."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from typing import cast
import uuid

from dooservice_agent.daemon.backup_round import BackupRound
from dooservice_db_agent.repositories import EnvironmentRepository, ProjectRepository
from dooservice_models import Environment, EnvironmentConfig, EnvironmentMode, LifecycleState, Project as ProjectStruct
from dooservice_sdk.backup.upkeep import BackupUpkeep

from .round_fakes import Backups, Sdk, Upkeep

UPKEEP = cast("type[BackupUpkeep]", Upkeep)


async def environment(name: str, mode: EnvironmentMode, state: LifecycleState) -> Environment:
    now = datetime.now(UTC)
    project = ProjectStruct(id=uuid.uuid4(), name=f"p-{name}", has_repository=False, created_at=now, updated_at=now)
    await ProjectRepository.save(project)
    env = Environment(
        id=uuid.uuid4(), name=name, project_id=project.id, mode=mode, config=EnvironmentConfig(), lifecycle_state=state
    )
    await EnvironmentRepository.save(env)
    return env


async def test_development_environments_are_looked_after_too(db) -> None:
    await environment("dev", EnvironmentMode.DEVELOPMENT, LifecycleState.ACTIVE)
    await environment("prod", EnvironmentMode.PRODUCTION, LifecycleState.ACTIVE)
    await environment("gone", EnvironmentMode.PRODUCTION, LifecycleState.DELETED)
    backups = Backups()

    await BackupRound(Sdk(backups), {}, UPKEEP).run()

    assert sorted(name for step, name in backups.calls if step == "retry") == ["dev", "prod"]


async def test_a_failing_retention_does_not_stop_the_rest(db) -> None:
    await environment("prod", EnvironmentMode.PRODUCTION, LifecycleState.ACTIVE)
    backups = Backups(retention_fails=True)

    await BackupRound(Sdk(backups), {}, UPKEEP).run()

    assert [step for step, _ in backups.calls] == ["retry", "retention", "release"]


async def test_an_environment_already_busy_is_left_for_the_next_round(db) -> None:
    busy = await environment("prod", EnvironmentMode.PRODUCTION, LifecycleState.ACTIVE)
    lock = asyncio.Lock()
    await lock.acquire()
    backups = Backups()

    await BackupRound(Sdk(backups), {busy.id: lock}, UPKEEP).run()

    assert backups.calls == []
