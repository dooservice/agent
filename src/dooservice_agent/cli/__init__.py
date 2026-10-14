"""DooService Agent CLI."""

from __future__ import annotations

from importlib.metadata import version
import sys

import cyclopts

from dooservice_sdk import CoreError

from .commands import (
    bootstrap_app,
    bridge_app,
    enroll_app,
    env_app,
    git_app,
    images_app,
    pg_app,
    pgdog_app,
    proxy_app,
    serve_app,
    systemd_app,
    update_app,
)
from .errors import ExitCode
from .output import output

app = cyclopts.App(
    name="dooservice-agent",
    version=version("dooservice-agent"),
    help="DooService Agent — infrastructure management and agent daemon",
)

app.command(serve_app)
app.command(systemd_app)
app.command(bootstrap_app)
app.command(enroll_app)
app.command(pg_app)
app.command(pgdog_app)
app.command(proxy_app)
app.command(bridge_app)
app.command(git_app)
app.command(env_app)
app.command(images_app)
app.command(update_app)


class AgentCli:
    """The agent's command line, as the console script starts it."""

    @staticmethod
    def main() -> None:
        try:
            app()
        except SystemExit:
            raise
        except KeyboardInterrupt:
            output.warn("Cancelled.")
            sys.exit(ExitCode.USER_CANCELLED)
        except CoreError as error:
            output.error(f"Error: {error}")
            sys.exit(ExitCode.GENERAL_ERROR)
        except Exception as error:
            output.error(f"Unexpected error: {error}")
            sys.exit(ExitCode.GENERAL_ERROR)
