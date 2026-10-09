"""Keeping the agent current without anybody logging into the server.

Two halves with different privileges. The agent runs as its own user and cannot replace
its binary or restart itself; all it does is report that it is healthy and, when the
panel asks, leave a request file. The updater is a root service started by a timer every
hour and by that file appearing; it reads the signed release manifest, decides, downloads
everything first, installs, restarts the agent, waits to hear it is healthy on the new
version, and puts the old binary back when it does not.

The manifest also names the gitd the agent travels with, downloaded with it and installed
once the agent is healthy; a gitd that does not answer is put back and reported, and the
agent does its git itself meanwhile. The images the server's containers run are the
agent's own business, in `daemon.platform`: they need Docker, not root.
"""

from __future__ import annotations

from .busy import BusyReport, IdleWait
from .paths import UpdaterLimits, UpdaterPaths
from .policy import UpdateDecision, UpdatePolicy
from .reports import FailedRelease, HealthReport, UpdateRequest, UpdaterState
from .run import UpdateRun
from .updater import Updater

__all__ = [
    "BusyReport",
    "FailedRelease",
    "HealthReport",
    "IdleWait",
    "UpdateDecision",
    "UpdatePolicy",
    "UpdateRequest",
    "UpdateRun",
    "Updater",
    "UpdaterLimits",
    "UpdaterPaths",
    "UpdaterState",
]
