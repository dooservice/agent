from __future__ import annotations

from .bootstrap import app as bootstrap_app
from .bridge import app as bridge_app
from .enroll import app as enroll_app
from .env import app as env_app
from .git import app as git_app
from .images import app as images_app
from .pg import app as pg_app
from .pgdog import app as pgdog_app
from .proxy import app as proxy_app
from .serve import app as serve_app
from .systemd import app as systemd_app
from .update import app as update_app

__all__ = [
    "bootstrap_app",
    "bridge_app",
    "enroll_app",
    "env_app",
    "git_app",
    "images_app",
    "pg_app",
    "pgdog_app",
    "proxy_app",
    "serve_app",
    "systemd_app",
    "update_app",
]
