"""The systemd side: the units the installed agent brings, and restarting them."""

from __future__ import annotations

import logging
import subprocess

from .paths import UpdaterPaths

log = logging.getLogger(__name__)


class Units:
    @staticmethod
    def rewrite() -> None:
        """The units the installed agent brings, gitd's among them, written again.

        Done before gitd is enabled too, and not only when the agent changes: a server whose
        agent arrived by another path has the binary and not the unit to start it with. When
        it fails, what it said is logged rather than lost.
        """
        done = subprocess.run(
            [str(UpdaterPaths.INSTALLED_BINARY), "agent", "install"],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        if done.returncode != 0:
            log.error("agent install failed: %s", (done.stderr or done.stdout).strip())

    @staticmethod
    def run(action: str, unit: str) -> bool:
        done = subprocess.run(["systemctl", action, unit], capture_output=True, text=True, timeout=120, check=False)
        if done.returncode != 0:
            log.error("systemctl %s %s failed: %s", action, unit, done.stderr.strip())
        return done.returncode == 0
