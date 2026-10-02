"""What this server can do with a repository, asked from the server itself.

A repository cloned every day with `git` can still answer "denied" to the orchestrator,
and from outside the two are indistinguishable: the answer arrives as one word on a
screen, naming neither the key that was tried nor what the far end said. This says it
here, where it happens.

It also prints what this binary carries inside: if the bundled libgit2 came without SSH
support, no `git@…` address can work however right the key is and however happily `git`
uses it.
"""

from __future__ import annotations

from pathlib import Path

import cyclopts
from dooservice_git import Repo
from dooservice_git.checkout import probe
import pygit2
from pygit2.enums import Feature

from ..context import open_sdk
from ..output import output

app = cyclopts.App(name="git", help="Check what this server can read, and with what")


@app.command
async def check(url: str, project: str = "") -> None:
    """Ask one repository what it takes to read it, with the keys of a project.

    Ejemplo:
        dooservice-agent git check git@github.com:acme/mine.git --project acme
    """
    output.info(f"pygit2 {pygit2.__version__} · libgit2 {pygit2.LIBGIT2_VERSION}")
    for name in ("HTTPS", "SSH", "THREADS", "NSEC"):
        has = bool(pygit2.features & getattr(Feature, name))
        output.info(f"  {name:8} {'sí' if has else 'NO'}")
    if not pygit2.features & Feature.SSH and url.startswith("git@"):
        output.warn("este binario no trae soporte SSH: ninguna dirección git@ puede funcionar")

    # With no project there are no keys to look at, and then the SDK need not be opened:
    # that way this runs even on a machine where the agent is not configured.
    if project:
        async with open_sdk() as sdk:
            keys = keys_of(sdk, project, url)
    else:
        keys = []
    for key in keys:
        output.info(f"clave: {key} — {'existe' if key.exists() else 'NO ESTÁ'}")
    answer = await probe(url, keys=keys)

    output.info(f"respuesta: {answer.access}")
    if answer.detail:
        output.info(f"motivo: {answer.detail}")
    if answer.branches:
        output.info(f"ramas: {', '.join(answer.branches[:8])}")
    if answer.readable:
        output.success("este servidor puede leer el repositorio")
    else:
        output.warn("this server cannot read it with what it has")


def keys_of(sdk, project: str, url: str) -> list[Path]:
    """The same keys a probe and a checkout would try, in the same order.

    Asked of `Keys`, which finds a repository's own key under either naming: by
    repository, and by the hashed address the older agents wrote.
    """
    named = Repo.of(url)
    if not project or named is None:
        return []
    own = sdk.git.keys.of_project(project).get(named)
    return [path for path in (own, sdk.git.where.project_key_path(project)) if path]
