"""What this server can do with a repository, asked from the server itself.

The platform decides how each repository is read from what GitHub says about it. When a
checkout still fails, this asks gitd the same question with the same credentials, here,
where the answer can be read whole: which credential went with it and what GitHub said.
"""

from __future__ import annotations

import cyclopts
from dooservice_git.checkout import Reading

from ..context import SdkContext
from ..output import output

app = cyclopts.App(name="git", help="Check what this server can read, and with what")


class GitCommands:
    """Reading repositories from this server."""

    @staticmethod
    @app.command
    async def check(url: str, project: str = "") -> None:
        """Ask one repository whether this server can read it, with the keys of a project.

        Ejemplo:
            dooservice-agent git check git@github.com:acme/mine.git --project acme
        """
        async with SdkContext.open_sdk() as sdk:
            credentials = sdk.git.credentials.of_project(project, Reading()) if project else []
            for one in credentials:
                output.info(f"clave: {one.ssh_key_path} para {one.url_prefix or 'cualquier repositorio'}")
            answer = await sdk.git.probe(url, credentials)

        output.info(f"respuesta: {answer.access}")
        if answer.failure is not None:
            output.info(f"motivo: {answer.failure.git_said}")
        if answer.branches:
            output.info(f"ramas: {', '.join(answer.branches[:8])}")
        if answer.access in ("ACCESS_PUBLIC", "ACCESS_REACHABLE"):
            output.success("este servidor puede leer el repositorio")
        else:
            output.warn("this server cannot read it with what it has")
