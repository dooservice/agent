"""An SDK reduced to what the backup round touches, recording what it was asked."""

from __future__ import annotations


class Project:
    name = "shop"


class Projects:
    async def get_by_id(self, project_id) -> Project:
        return Project()


class Backups:
    def __init__(self, retention_fails: bool = False) -> None:
        self.retention_fails = retention_fails
        self.calls: list[tuple[str, str]] = []

    async def retry_uploads(self, environment, project_name) -> int:
        self.calls.append(("retry", environment.name))
        return 1

    async def apply_retention(self, environment_id, project_name) -> list:
        self.calls.append(("retention", str(environment_id)))
        if self.retention_fails:
            raise RuntimeError("database locked")
        return []

    async def list(self, environment_id) -> list:
        return []

    def release_local_copies(self, environment, project_name, backups) -> int:
        self.calls.append(("release", environment.name))
        return 0


class Upkeep:
    def __init__(self, backups: Backups) -> None:
        self.backups = backups

    async def retry_uploads(self, environment, project_name) -> int:
        return await self.backups.retry_uploads(environment, project_name)

    def release_local_copies(self, environment, project_name, backups) -> int:
        return self.backups.release_local_copies(environment, project_name, backups)


class Sdk:
    def __init__(self, backups: Backups) -> None:
        self.projects = Projects()
        self.backups = backups
