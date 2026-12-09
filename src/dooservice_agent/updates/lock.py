"""One update at a time on a server.

The hourly timer, the panel's request and an `update run` typed by hand all stage into the
same folder: two at once would each move the other's download away. The second waits for
the first, and then finds the release already in place.
"""

from __future__ import annotations

import fcntl
import logging
import os
from types import TracebackType

from .paths import UpdaterPaths

log = logging.getLogger(__name__)


class UpdaterLock:
    """An exclusive lock on a file in the updater's folder, held while a run lasts. The
    kernel lets go of it when the process ends, however it ends."""

    def __init__(self) -> None:
        self.descriptor = -1

    def __enter__(self) -> UpdaterLock:
        UpdaterPaths.UPDATER_DIR.mkdir(mode=0o755, parents=True, exist_ok=True)
        path = UpdaterPaths.UPDATER_DIR / UpdaterPaths.LOCK_NAME
        self.descriptor = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(self.descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            log.info("Another update is running; waiting for it to finish")
            fcntl.flock(self.descriptor, fcntl.LOCK_EX)
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        fcntl.flock(self.descriptor, fcntl.LOCK_UN)
        os.close(self.descriptor)
        self.descriptor = -1
