"""Checking that this server can open a bridge at all.

A bridge is a container built from an environment's own Odoo image with a small payload
mounted into it. The payload travels inside this binary and is written to disk the first
time it is needed, which is the part that has no other way of being verified: if it is
missing, nothing fails here — the container starts and dies from inside, saying a file
does not exist, in a log nobody is watching.
"""

from __future__ import annotations

from pathlib import Path

import cyclopts

from dooservice_sdk.bridge.constants import RUNTIME_FILES
from dooservice_sdk.bridge.materialize import BridgeRuntime

from ..context import SdkContext
from ..output import output

app = cyclopts.App(name="bridge", help="Check what the bridge needs on this server")


class BridgeCommands:
    """The bridge into an environment's Odoo."""

    @staticmethod
    @app.command
    async def check() -> None:
        """Write the bridge payload to disk and report where it landed."""
        async with SdkContext.open_sdk() as sdk:
            directory = Path(sdk.config.data_dir) / "bridge"
            written = BridgeRuntime.materialize(directory)

        for name in RUNTIME_FILES:
            file = Path(written) / name
            output.info(f"{file} — {file.stat().st_size} bytes")
        output.success("The bridge payload is on disk and ready to be mounted.")
