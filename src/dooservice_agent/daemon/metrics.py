"""What a heartbeat says about the machine: how long it has been up, its last backup, and its load."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
import logging
import time

import psutil

from dooservice_db_agent.repositories import BackupRepository
from dooservice_models import BackupStatus

from .constants import GIGABYTE

log = logging.getLogger(__name__)


@dataclass
class ServerMetrics:
    """One reading. A figure that could not be measured stays None rather than costing the heartbeat."""

    uptime_seconds: int
    last_backup_at: str | None = None
    last_backup_ok: bool | None = None
    cpu_percent: float | None = None
    mem_percent: float | None = None
    mem_used_gb: float | None = None
    mem_total_gb: float | None = None
    disk_used_gb: float | None = None
    disk_total_gb: float | None = None

    @classmethod
    async def read(cls, started_at: float, data_root: str = "") -> ServerMetrics:
        metrics = cls(uptime_seconds=int(time.monotonic() - started_at))
        await metrics.read_backup()
        await asyncio.to_thread(metrics.read_load, data_root)
        return metrics

    async def read_backup(self) -> None:
        try:
            backup = await BackupRepository.get_latest_finished()
        except Exception:
            log.exception("Failed to collect backup metrics for heartbeat")
            return
        if backup is not None:
            self.last_backup_at = backup.created_at
            self.last_backup_ok = backup.status == BackupStatus.COMPLETED

    @staticmethod
    def fullest(data_root: str):
        """The system disk or the one Docker keeps PostgreSQL on, whichever has less room."""
        disks = [psutil.disk_usage("/")]
        if data_root:
            try:
                disks.append(psutil.disk_usage(data_root))
            except OSError:
                log.warning("Could not read the disk of %s", data_root)
        return max(disks, key=lambda disk: disk.percent)

    def read_load(self, data_root: str = "") -> None:
        try:
            self.cpu_percent = psutil.cpu_percent(interval=0.1)
            memory = psutil.virtual_memory()
            disk = self.fullest(data_root)
        except Exception:
            log.exception("Failed to collect system metrics for heartbeat")
            return
        self.mem_percent = memory.percent
        self.mem_used_gb = round(memory.used / GIGABYTE, 2)
        self.mem_total_gb = round(memory.total / GIGABYTE, 2)
        self.disk_used_gb = round(disk.used / GIGABYTE, 2)
        self.disk_total_gb = round(disk.total / GIGABYTE, 2)
