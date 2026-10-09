# Las imágenes de Docker de la plataforma

Qué es una revisión, cómo se construye, cómo llega a los servidores, en qué estado está
cada imagen en un servidor y qué hacer —y qué no— con ellas. El proceso general de
actualización está en [actualizaciones.md](actualizaciones.md); si es la primera vez, empieza
por su sección [En corto](actualizaciones.md#en-corto).

- [En una página](#en-una-página)
- [Qué imágenes son de la plataforma](#qué-imágenes-son-de-la-plataforma)
- [La revisión](#la-revisión)
- [Construir](#construir)
- [Fijar: la plataforma](#fijar-la-plataforma)
- [El ritmo](#el-ritmo)
- [En el servidor: el ciclo de vida de una imagen](#en-el-servidor-el-ciclo-de-vida-de-una-imagen)
- [Los entornos y su revisión](#los-entornos-y-su-revisión)
- [Volver atrás](#volver-atrás)
- [Ver y limpiar en un servidor](#ver-y-limpiar-en-un-servidor)
- [Lo que no hay que hacer](#lo-que-no-hay-que-hacer)
- [Dónde está cada cosa](#dónde-está-cada-cosa)

---

## En una página

1. **Construir** sube cada imagen con una **revisión**, su fecha: `dooservice-odoo:18.0-20261010`.
   No llega a ningún servidor.
2. **Fijar** (`make platform`) elige qué revisiones usan los servidores y lo firma: eso es
   una plataforma. Es una decisión, y es la única que cambia imágenes.
3. **Repartir**: la plataforma pasa por los anillos (`internal` → `canary` → `early` →
   todos), con freno.
4. **En el servidor**, el agente descarga cada imagen por su revisión, comprueba su digest,
   y cada contenedor la toma solo en su momento. Nada se borra mientras se use.

Un arreglo del agente (`make bump`) **nunca** cambia una imagen: lleva las de la plataforma
publicada.

---

## Qué imágenes son de la plataforma

| Imagen | Para qué | Versiones |
|---|---|---|
| `ghcr.io/dooservice/dooservice-odoo` | Cada entorno de Odoo | 16.0 a 20.0 |
| `ghcr.io/dooservice/dooservice-operator` | La consola de un entorno de desarrollo | 16.0 a 20.0 |
| `ghcr.io/dooservice/dooservice-postgres` | El PostgreSQL compartido del servidor | 16, 17, 18 |
| `ghcr.io/pgdogdev/pgdog` | El pooler de conexiones | la fijada, `v0.1.34` |
| `traefik` | El proxy | la fijada, `v3.7.14` |

Las tres primeras se construyen en el repo `docker-images`. Las dos últimas son de otros y
se fijan por su versión.

---

## La revisión

Una revisión es **la fecha de un build**, como en las imágenes oficiales de Odoo:

```
dooservice-odoo:18.0-20261010
dooservice-operator:18.0-20261010
dooservice-postgres:16-20261010
```

- Un build pone **la misma revisión a todas sus imágenes**.
- Una revisión **no se mueve nunca**: lo que una plataforma fijó tiene que seguir donde estaba.
  Por eso, si el mismo día hay un segundo build, lleva `-2`, luego `-3`:
  `18.0-20261010-2`.
- Además de la revisión, cada build mueve la etiqueta de siempre (`18.0`). Esa etiqueta no
  la usa ningún servidor: solo sirve para que `platform.toml` diga qué seguir.
- Las imágenes de antes de este formato tienen fecha y hora (`18.0-20261009-0718`) y siguen
  valiendo.

En el panel una revisión se lee por su fecha: `Odoo 18.0 · rev. 10 oct`.

---

## Construir

Siempre en GitHub, nunca en un servidor: una imagen de Odoo y su consola son unos 8 GB, y el
disco de un servidor tiene los datos de sus clientes.

```bash
gh workflow run build.yml --repo dooservice/docker-images                  # todas
gh workflow run build.yml --repo dooservice/docker-images -f versions=18.0 # una versión
gh workflow run build.yml --repo dooservice/docker-images -f postgres=false
```

El workflow (`docker-images/.github/workflows/build.yml`):

1. Decide la revisión: la fecha de hoy, o `-2`, `-3` si ya existe.
2. Construye cada versión de Odoo en su propia máquina, y su consola justo después.
3. Construye Postgres 16, 17 y 18.
4. Sube cada imagen con su revisión y con la etiqueta de siempre.

Después del build, y antes de fijarlo, se escribe su entrada en `docker-images/CHANGELOG.md`
con una sección `### Novedades`: una línea por cambio y por idioma (`- es:`, `- en:`), escrita
para el cliente. `make platform` no firma un build sin ella, y el panel se la muestra a los
servidores que reciben esa plataforma.

Un build de una sola versión solo crea esa revisión: la plataforma siguiente puede mezclar
revisiones (18.0 del 10, las demás del 2), y su nota lo dice.

---

## Fijar: la plataforma

```bash
cd dooservice-agent && make platform
```

1. Lee `platform.toml`, que dice qué seguir: `dooservice-odoo:18.0`.
2. Pregunta al registro qué digest tiene ahora esa etiqueta y qué revisión le corresponde.
3. Una imagen que no cambió respecto a la plataforma publicada conserva su revisión.
4. Firma la plataforma, la guarda para poder volver a ella y la publica en `internal`.
5. El resumen de la ejecución dice qué trae, imagen por imagen:
   `odoo 18.0: 18.0-20261002 → 18.0-20261010`, `postgres: 16-20261002, unchanged`.

Un servidor nunca descarga «lo último»: descarga exactamente lo que la plataforma firmó.

---

## El ritmo

| Qué | Cuándo |
|---|---|
| Build de imágenes y `make platform` | Una vez por semana, o cada dos |
| Release del agente (`make bump`) | Cuando haga falta; no cambia imágenes |
| Plataforma urgente | Solo por seguridad |

Cada plataforma nueva empieza otra vez por `internal`: si se publican varias al día, ninguna
madura en los anillos y a los clientes no les llega nada. Agrupar es lo que hace que el freno
proteja.

Una plataforma con un Odoo nuevo es **una actualización de Odoo** para los clientes: se
anuncia, se prueba antes en un entorno con Enterprise, y no se mezcla con cambios del agente.

---

## En el servidor: el ciclo de vida de una imagen

```
disponible → adoptada → en uso → anterior → eliminada
```

| Estado | Qué quiere decir |
|---|---|
| **Disponible** | Descargada por su revisión y con el digest comprobado. Antes de tocar nada; no corta servicio |
| **Adoptada** | La plataforma está adoptada: todo lo nuevo (entornos, consolas, copias) se crea con ella |
| **En uso** | Un contenedor la usa. No se borra, ni se le quita el nombre, mientras la use |
| **Anterior** | La de la plataforma anterior, guardada para volver atrás. **Solo de Odoo y Postgres** |
| **Eliminada** | Ni fijada, ni anterior, ni en uso: el agente la borra |

Reglas que el agente cumple siempre:

- Se descargan las imágenes de las versiones de Odoo que usan los entornos del servidor, y
  las de consola de sus entornos de desarrollo. Una versión nueva se descarga al crear el
  primer entorno con ella, y antes se comprueba que hay sitio: si no lo hay, el entorno no se
  crea y lo dice.
- Antes de descargar nada se comprueba que hay al menos 5 GB libres.
- Cada imagen se ve por su revisión, nunca por un digest, también en `docker ps`.
- Las consolas, Traefik y PgDog viejos se borran en cuanto nadie los usa; de Odoo y Postgres
  se guarda la anterior.
- Las imágenes de otros que haya en el servidor no se miran nunca.

PostgreSQL, PgDog y Traefik se cambian a su revisión nueva en la ventana de mantenimiento, de
uno en uno, comprobando que responden y volviendo al anterior si no.

---

## Los entornos y su revisión

Cada entorno corre una revisión. Cuando la plataforma trae una nueva para su versión de Odoo,
el entorno la toma:

- en su **próximo despliegue**, que ya lo reiniciaba;
- en la **ventana de mantenimiento**, si pasan 14 días sin desplegar, con copia previa en
  producción;
- cuando alguien pulsa **«Aplicar ahora»**.

Si no arranca con la nueva, vuelve solo a la que tenía y no se le vuelve a intentar hasta
que la plataforma traiga otra (o alguien pulse «Reintentar»).

En el panel, una línea en los ajustes del entorno:

```
Odoo 18.0 · rev. 10 oct ✓
Odoo 18.0 · rev. 2 oct → 10 oct disponible        [Aplicar ahora]
Odoo 18.0 · rev. 2 oct · la de 10 oct no arrancó  [Reintentar]
```

---

## Volver atrás

Si una plataforma trajo una imagen mala:

```bash
make rollback PLATFORM=2026.10.09.0737
```

- Firma de nuevo una plataforma con **las imágenes** de aquella, en el mismo anillo al que
  había llegado la mala, así que cada servidor que la tomó vuelve en menos de una hora.
- Los servidores tienen la imagen anterior de Odoo y Postgres en disco: vuelven sin
  descargar.
- **El agente no vuelve atrás**: un servidor nunca instala un agente más viejo. Un fallo del
  agente se arregla hacia delante, con otra versión.
- Solo se puede volver a plataformas publicadas desde que se guardan (desde el agente 1.94.0).

---

## Ver y limpiar en un servidor

```bash
dooservice-agent images         # cada imagen de la plataforma y su estado
dooservice-agent images clean   # borra lo que sobra, sin riesgo
```

```
Image                                              Id             Stands
ghcr.io/dooservice/dooservice-odoo:18.0-20261010   a88de5790871   pinned
ghcr.io/dooservice/dooservice-odoo:18.0-20261002   4a756bb1238d   previous
ghcr.io/dooservice/dooservice-odoo:18.0            476aa7a48a7b   in use
ghcr.io/dooservice/dooservice-odoo@sha256:5bd0…    5bd00a876acb   left over
```

`clean` borra solo lo que está `left over`: nunca lo fijado, lo anterior, lo que usa un
contenedor ni las imágenes de otros (ni otro Traefik, ni el orquestador).

---

## Lo que no hay que hacer

- **`docker system prune --all` o `docker image prune -a` en un servidor.** Borran lo que el
  agente acaba de descargar para la próxima ventana, le quitan el nombre a lo que está en uso
  y le obligan a descargarlo todo otra vez. Para eso está `dooservice-agent images clean`.
- **`docker rmi` a mano** de imágenes de la plataforma. Con Docker 29, quitar el nombre por
  digest de una imagen quita también su revisión.
- **Construir imágenes en un servidor.** Llenan el disco; se construyen en GitHub.
- **Mover una revisión** (volver a subir `18.0-20261010` con otro contenido). Un servidor que
  la fijó dejaría de encontrarla; un build nuevo lleva `-2`.

---

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Construir y la revisión | `docker-images/.github/workflows/build.yml`, `*/build.sh` |
| Qué seguir | `dooservice-agent/platform.toml` |
| Fijar, guardar y la nota | `dooservice-agent/scripts/platform_images.py`, `manifest_writer.py`, `published.py` |
| Volver atrás | `dooservice-agent/.github/workflows/rollback.yml` |
| Descargar, nombrar, quitar | core: `dooservice_docker/client.py` (`ensure_image`), `images.py` (`remove_unused`) |
| El ciclo de vida en el servidor | core: `dooservice_sdk/platform/` (`pins.py`, `convergence.py`, `downloads.py`) |
| `images` y `images clean` | core: `platform/inventory.py`; agente: `cli/commands/images.py` |
| La línea del entorno en el panel | app: `modules/environments/components/odoo_image_card.tsx` |
