"""Qué puede hacer este servidor con un repositorio, preguntado desde el propio servidor.

Un repositorio que se clona todos los días con `git` puede contestar "denegado" al
orquestador, y desde fuera las dos cosas son indistinguibles: la respuesta llega como una
palabra en una pantalla, sin decir con qué clave se intentó ni qué dijo el servidor. Esto
lo dice aquí, donde ocurre.

También imprime lo que lleva dentro este binario: si el libgit2 empaquetado se quedó sin
soporte de SSH, ninguna dirección `git@…` puede funcionar por mucho que la clave sea la
correcta y `git` la use sin problema.
"""

from __future__ import annotations

from pathlib import Path

import cyclopts
import pygit2
from pygit2.enums import Feature

from dooservice_sdk.git import repos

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

    # Sin proyecto no hay claves que mirar, y entonces tampoco hace falta abrir el SDK:
    # así esto se puede ejecutar aunque el agente no esté configurado en esta máquina.
    if project:
        async with open_sdk() as sdk:
            keys = keys_of(sdk, project, url)
    else:
        keys = []
    for key in keys:
        output.info(f"clave: {key} — {'existe' if key.exists() else 'NO ESTÁ'}")
    answer = await repos.probe(url, keys=keys)

    output.info(f"respuesta: {answer.access}")
    if answer.detail:
        output.info(f"motivo: {answer.detail}")
    if answer.branches:
        output.info(f"ramas: {', '.join(answer.branches[:8])}")
    if answer.readable:
        output.success("este servidor puede leer el repositorio")
    else:
        output.warn("este servidor no puede leerlo con lo que tiene")


def keys_of(sdk, project: str, url: str) -> list[Path]:
    """Las mismas claves que probarían un sondeo y un checkout, en el mismo orden."""
    if not project:
        return []
    return [
        sdk.git.submodule_key_dir(project, url) / "id_ed25519",
        sdk.git.project_key_path(project),
    ]
