"""This server's environments, looked at from the server itself.

The agent checks the mounts by itself when it starts, but that cannot be seen from
outside: finding nothing to redo and being unable to look are too much alike. Here it is
run by hand and answers environment by environment.
"""

from __future__ import annotations

import cyclopts

from ..context import SdkContext
from ..output import output

app = cyclopts.App(name="env", help="Check and repair this server's environments")

COLOURS = {
    "rebuilt": "green",
    "already mounted": "dim",
    "no container": "yellow",
    "failed": "red",
}


class EnvCommands:
    """Environments on this server."""

    @staticmethod
    @app.command
    async def remount() -> None:
        """Rebuild the containers that do not mount the addons where they belong.

        Deletes no directories and no volumes: it stops the container, creates it again with
        today's mounts and starts it if it was running.
        """
        async with SdkContext.open_sdk() as sdk:
            report = await sdk.environments.remount_addons()

        if not report:
            output.warn("this server has no environments to check")
            return

        table = output.table(["Environment", "What was done", "Detail"])
        for line in report:
            colour = COLOURS.get(line.outcome, "")
            table.add_row(
                line.environment, f"[{colour}]{line.outcome}[/{colour}]" if colour else line.outcome, line.detail
            )
        output.render(table)

        rebuilt = [line for line in report if line.outcome == "rebuilt"]
        failed = [line for line in report if line.outcome == "failed"]
        if rebuilt:
            output.success(f"{len(rebuilt)} container(s) rebuilt")
        if failed:
            output.error(f"{len(failed)} could not be rebuilt")
