"""The platform's images on this server, looked at and cleaned without `docker prune`.

`docker prune` cannot tell an image the agent has just downloaded for the next window from
one nobody needs, and it takes the readable names away. This lists every image of ours with
where it stands, and cleans only what is left over: never what a container uses, what the
platform pins, the previous platform's images or anybody else's.
"""

from __future__ import annotations

import cyclopts

from dooservice_sdk.platform.inventory import ImageInventory, ImageStanding

from ..context import SdkContext
from ..output import output

app = cyclopts.App(name="images", help="See and clean the platform's images on this server")

COLOURS = {
    ImageStanding.PINNED: "green",
    ImageStanding.PREVIOUS: "cyan",
    ImageStanding.IN_USE: "yellow",
    ImageStanding.LEFT_OVER: "dim",
}


class ImagesCommands:
    """The platform's images on this server."""

    @staticmethod
    @app.default
    async def show() -> None:
        """Every image of ours with where it stands: pinned, previous, in use or left over."""
        async with SdkContext.open_sdk() as sdk:
            rows = await ImageInventory(sdk.docker, sdk.pins).rows()
        if not rows:
            output.warn("no platform images on this server")
            return
        table = output.table(["Image", "Id", "Stands"])
        for row in rows:
            colour = COLOURS[row.standing]
            short_id = row.image_id.removeprefix("sha256:")[:12]
            table.add_row("\n".join(row.names), short_id, f"[{colour}]{row.standing}[/{colour}]")
        output.render(table)

    @staticmethod
    @app.command
    async def clean() -> None:
        """Remove what is left over. What a container uses, what is pinned and the previous
        platform's images stay; the daemon refuses anything that turns out to be in use."""
        async with SdkContext.open_sdk() as sdk:
            removed = await ImageInventory(sdk.docker, sdk.pins).clean()
        if not removed:
            output.info("nothing left over")
            return
        for row in removed:
            output.success(f"removed {', '.join(row.names)}")
