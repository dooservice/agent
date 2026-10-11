# Actualizaciones de los servidores

Cómo llega una actualización a los servidores de los clientes sin entrar a ninguno, y qué
hacer cuando algo falla. Las imágenes de Docker tienen su propio documento:
[imagenes.md](imagenes.md).

## En una página

1. Todo lo que corre en un servidor viaja en **una plataforma**: un manifiesto firmado con
   la versión del agente, la de gitd y la de cada imagen. Se llama por su mes y su número:
   **`2026.10.3`** es la tercera de octubre de 2026.
2. Una plataforma nueva empieza en **`canary`** y avanza sola, una vez por hora, si sus
   servidores van bien:

   | Anillo | Quién | Tiempo mínimo |
   |---|---|---|
   | `canary` | Nuestros servidores con clientes, en `platform.toml` → `[rings] canary` | 24 h |
   | `early` | Clientes que marcaron «Recibir las actualizaciones antes» | 48 h |
   | `stable` | Todos | — |

3. Si un servidor que ya la tiene falla, **se frena sola** y GitHub manda un correo.
4. Cada servidor la instala en su **ventana de mantenimiento**. El agente se reinicia en
   cuanto no tiene trabajos, porque eso no corta nada.
5. Los entornos de Odoo **nunca se reinician por sorpresa**: toman su imagen nueva al
   desplegar, con «Aplicar ahora», o en la ventana a los 14 días.

## Comandos

Todos desde esta carpeta:

| Comando | Qué hace |
|---|---|
| `make bump VERSION=1.104.0` | Agente nuevo: prueba, compila, sube y crea una plataforma nueva en `canary`, con las imágenes publicadas |
| `make images` | Imágenes nuevas: una plataforma nueva en `canary` con las de `platform.toml` y el mismo agente |
| `make status` | Qué plataforma está publicada, en qué anillo, desde cuándo y cuándo pasa al siguiente |
| `make promote RING=early` | La adelanta a `early` o `stable` sin esperar; también reanuda una frenada |
| `make security` | Un arreglo de seguridad: a todos ya, sin esperar ventanas, y nadie por debajo de este agente |
| `make halt` | La frena donde esté |
| `make rollback PLATFORM=2026.10.2` | Vuelve a las imágenes de esa plataforma, en el mismo anillo. El agente no vuelve atrás: se arregla con otro `make bump` |
| `make rollout` | Ejecuta ya la pasada de cada hora |

Ninguno instala nada: solo mueven el permiso. Cada servidor lo aplica en la siguiente hora.

## Qué está en `platform.toml`

```toml
[gitd]
version = "0.4.0"                       # el gitd que viaja con el agente

[rings]
canary = ["dooservice-agent-1"]         # nuestros servidores: identificador del panel

[infrastructure]                        # postgres, pgdog, traefik
[odoo]                                  # una imagen por versión de Odoo
[operator]                              # la consola de cada versión
```

Cambiar gitd o la lista de `canary` es editar este fichero y subirlo; se aplica en la
siguiente plataforma o promoción. Las imágenes van por etiqueta y se fijan por digest al
firmar.

## Para no esperar

| Quieres | Haces |
|---|---|
| Un servidor ya, sin esperar su ventana | «Actualizar ahora» en su ficha del panel |
| Un entorno con su imagen nueva | «Aplicar ahora» en los ajustes del entorno |
| Todos con permiso, instalando esta noche | `make promote RING=stable` |
| Todos ya, por seguridad | `make bump` con el arreglo y después `make security` |

`make security` no reinicia entornos de Odoo fuera de su ventana: solo les quita los 14
días de espera. Tampoco se salta la prueba antes de publicar.

## Horarios de cada servidor

Desde el panel, en la ficha del servidor:

| Ajuste | Qué decide | Por defecto |
|---|---|---|
| Zona horaria | En qué hora se lee la ventana | La del sistema del servidor |
| Actualizaciones automáticas | Apagadas: solo lo obligatorio o lo pedido desde el panel | Encendidas |
| Ventana de mantenimiento | Cuándo se cambian PostgreSQL, PgDog y Traefik, y se renuevan los entornos | 02:00–05:00 |
| Recibir las actualizaciones antes | Entra en el anillo `early` | No |

## El freno

Antes de pasar de anillo, la pasada de cada hora pregunta al orquestador por los servidores
que ya la tienen y la frena si alguno deshizo un paso, si más del 5 % dejó de dar señales o
si sus trabajos fallan más del doble que la semana anterior. Una frenada sigue con
`make promote RING=…` cuando se entiende qué pasó, o con un `make bump` que lo arregle.

## La prueba antes de publicar

`make bump` no publica nada hasta que el agente que corren hoy los servidores se actualiza
a la versión nueva en una máquina de GitHub con systemd, como hará en cada servidor. Las
migraciones de la base del agente tienen además su propia prueba en el core: una columna
obligatoria sin valor por defecto en la base no pasa.

## Si algo falla

| Síntoma | Dónde mirar |
|---|---|
| La versión no llega a un servidor | `make status` (¿llegó su anillo?), su ventana, si tiene las automáticas apagadas y su disco en el panel |
| El rollout se frenó | El correo de GitHub y el paso «Decide» de la pasada; luego el servidor en el panel |
| Una pieza volvió atrás | `journalctl -u dooservice-agent` en ese servidor; se reintenta con la siguiente plataforma |
| El release falló en la prueba | El paso «Upgrade test»; no se publicó nada |

En un servidor, si hace falta entrar:

```bash
dooservice-agent update status                 # versión, última sana, si volvió atrás
journalctl -u dooservice-agent-update -n 100   # el actualizador
journalctl -u dooservice-agent -n 200          # el agente y la plataforma
dooservice-agent images                        # las imágenes y su estado
```

## Reglas para no romper a nadie

- En el manifiesto y en el protocolo solo se **añaden** campos, con valor por defecto. Un
  agente viejo ignora lo que no conoce: por eso `stable` se escribe `all` en el manifiesto.
- Lo nuevo se anuncia como capacidad en el latido y el panel solo lo ofrece donde existe.
- Un cambio que rompe va en tres plataformas: lo nuevo junto a lo viejo, lo nuevo por
  defecto, y la retirada de lo viejo con `make security`.

## Configuración

En GitHub, repo `dooservice/agent`: los secretos `AGENT_SIGNING_KEY`, `GH_PAT`,
`CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` y `ROLLOUT_TOKEN`, y las variables
`R2_BUCKET` y `ORCHESTRATOR_URL`. En el orquestador, `[agents] releases_url` y
`rollout_token`.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Qué se envía y a quién primero | `platform.toml` |
| Firmar, anillos, freno, nombre, estado | `scripts/sign_release.py`, `manifest_writer.py`, `release_rings.py`, `rollout.py`, `platform_status.py` |
| Workflows | `.github/workflows/release.yml` (agente), `platform.yml` (todo lo demás), `rollout.yml` (cada hora) |
| Manifiesto | core: `dooservice_transport/manifest.py`, `platform.py` |
| Actualizador en el servidor | `src/dooservice_agent/updates/` |
| Estado por servidor, freno, avisos | orquestador: `modules/agents/`, `modules/alerts/detector.py` |
