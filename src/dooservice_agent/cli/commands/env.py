"""Los entornos de este servidor, mirados desde el propio servidor.

El repaso de montajes lo hace el agente solo al arrancar, pero desde fuera no se ve: si
no encuentra nada que rehacer y si no puede mirar se parecen demasiado. Aquí se lanza a
mano y contesta entorno por entorno.
"""

from __future__ import annotations

import cyclopts

from ..context import open_sdk
from ..output import output

app = cyclopts.App(name="env", help="Check and repair this server's environments")

COLOURS = {
    "recreado":       "green",
    "ya montaba":     "dim",
    "sin contenedor": "yellow",
    "falló":          "red",
}


@app.command
async def remount() -> None:
    """Rehacer los contenedores que no montan los addons donde toca.

    No borra directorios ni volúmenes: para el contenedor, lo vuelve a crear con los
    montajes de hoy y lo arranca si estaba arrancado.
    """
    async with open_sdk() as sdk:
        report = await sdk.environments.remount_addons()

    if not report:
        output.warn("este servidor no tiene entornos que repasar")
        return

    table = output.table(["Entorno", "Qué se hizo", "Detalle"])
    for line in report:
        colour = COLOURS.get(line.outcome, "")
        table.add_row(line.environment, f"[{colour}]{line.outcome}[/{colour}]" if colour else line.outcome, line.detail)
    output.render(table)

    recreated = [line for line in report if line.outcome == "recreado"]
    failed    = [line for line in report if line.outcome == "falló"]
    if recreated:
        output.success(f"{len(recreated)} contenedor(es) rehecho(s)")
    if failed:
        output.error(f"{len(failed)} no se pudo(pudieron) rehacer")
