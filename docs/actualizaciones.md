# Actualizaciones de los servidores

Cómo se mantiene al día todo lo que corre en los servidores de los clientes —el agente,
gitd, las imágenes de Docker y la infraestructura— sin entrar a ninguno, y qué hacer cuando
algo se tuerce.

- [En corto](#en-corto)
- [La idea en una página](#la-idea-en-una-página)
- [Qué se actualiza](#qué-se-actualiza)
- [La plataforma](#la-plataforma)
- [Los anillos](#los-anillos)
- [Cuándo pasa cada cosa](#cuándo-pasa-cada-cosa)
- [El freno](#el-freno)
- [Qué hace cada servidor, paso a paso](#qué-hace-cada-servidor-paso-a-paso)
- [Los entornos de Odoo](#los-entornos-de-odoo)
- [Comandos](#comandos)
- [Una actualización de seguridad urgente](#una-actualización-de-seguridad-urgente)
- [La prueba antes de publicar](#la-prueba-antes-de-publicar)
- [Configuración](#configuración)
- [Ver cómo va](#ver-cómo-va)
- [Problemas frecuentes](#problemas-frecuentes)
- [Reglas para no romper a nadie](#reglas-para-no-romper-a-nadie)
- [La base de datos del agente](#la-base-de-datos-del-agente)
- [Las imágenes de Docker](#las-imágenes-de-docker) → [imagenes.md](imagenes.md)
- [Dónde está cada cosa](#dónde-está-cada-cosa)

---

## En corto

Lo justo para entender cómo llega una actualización a los servidores, sin detalles. El
resto del documento es la referencia completa.

### 1. El paquete: la plataforma

Todo lo que corre en un servidor viaja en **un solo paquete firmado**, la plataforma:

```
┌──────────────── PLATAFORMA (un paquete firmado) ────────────────┐
│  versión del agente y de gitd   +   versión de cada imagen Docker │
│  (los programas)                    (odoo, consola, postgres…)    │
└───────────────────────────────────────────────────────────────────┘
```

Solo hay dos formas de crear un paquete nuevo:

| Si cambiaste… | Ejecutas | El paquete nuevo lleva |
|---|---|---|
| El código del agente | `make bump VERSION=x.y.z` | agente nuevo + **las mismas** imágenes |
| Las imágenes (después de construirlas) | `make platform` | el **mismo** agente + imágenes nuevas |

Construir imágenes (`gh workflow run build.yml --repo dooservice/docker-images`) **no las
lleva a ningún servidor**: se quedan en ghcr hasta que un `make platform` las mete en un
paquete.

### 2. Las puertas: los anillos

El paquete no llega a todos a la vez. Pasa por **puertas**, y en cada una espera un tiempo
mínimo antes de pasar a la siguiente:

| Puerta (anillo) | Quién está | Espera mínima ahí | Para qué |
|---|---|---|---|
| `internal` | Servidores de prueba, sin clientes (variable `AGENT_INTERNAL`) | **2 horas** | Ver que no rompe nada básico |
| `canary` | Nuestros servidores con clientes reales (variable `AGENT_CANARY`) | **24 horas** | Un día entero de uso real |
| `early` | Clientes que marcaron «Recibir las actualizaciones antes» | **48 horas** | Dos días más con pocos clientes |
| `all` | Todos los demás | — (última puerta) | — |

Una puerta **vacía no se espera**: se salta en la siguiente pasada.

```
 crear el paquete          de puerta en puerta                         parar / volver
 ────────────────          ───────────────────                         ──────────────
 make bump                 internal → canary → early → all             make halt
 make platform                  ▲         ▲        ▲                   make rollback
                                │         │        │
                     el guardia (rollout) lo pasa solo cada hora,
                     o lo llevas tú a mano (promote)
```

### 3. Los dos relojes

Esto es lo que más confunde: hay **dos relojes distintos**.

**Reloj 1: el guardia da el permiso.** Es el workflow `rollout` de GitHub. Corre **cada hora
en el minuto 17** (13:17, 14:17, 15:17…). Cada vez mira si el paquete ya esperó lo que toca
en su puerta y, si es así, lo pasa a la siguiente. **Solo da permiso; no instala nada.** El
minuto 17 y no las :00 es porque a las :00 GitHub tiene la cola llena y retrasa las tareas.

**Reloj 2: el servidor instala.** Cada servidor pregunta **cada hora** «¿tengo permiso para
algo nuevo?». Si lo tiene:

- **Lo que no molesta lo hace enseguida**: descargar las imágenes. La siguiente consola que se
  abra ya usa la nueva.
- **Lo que corta servicio lo deja para su ventana de mantenimiento** (de 2 a 5 h si nadie la
  cambió): PostgreSQL, PgDog y Traefik. Además de la pregunta de cada hora, el agente hace una
  justo al abrirse la ventana (30 s después), así que empiezan a la hora de apertura.
- **El agente y gitd se reinician a cualquier hora en que no tengan trabajos**, porque no cortan
  ningún contenedor. Si el dueño le puso una ventana propia al agente, esperan a esa.
- **Los entornos de Odoo** toman su imagen nueva en su próximo despliegue, con «Aplicar
  ahora», o en la ventana si llevan 14 días sin desplegar.

Las horas se ponen **desde el panel**, en la tarjeta «Plataforma» del servidor: su zona
horaria, la ventana de mantenimiento, la del agente y si se actualiza solo. Se leen en la
zona elegida; sin ella, en la del sistema del servidor, que el panel muestra. Un servidor en
UTC sin zona elegida tiene la ventana de 2 a 5 UTC, que en Perú (UTC−5) son **de 21:00 a
00:00**: se arregla eligiendo `America/Lima`. Hasta que el orquestador le manda sus horas, un
servidor usa esas mismas por defecto. Ver [Horarios](#horarios).

### 4. Un ejemplo con horas reales

Un paquete publicado un viernes a las 13:19, hora de Perú, con `internal` vacío y agent-1 en
`canary`:

```
vie
 13:19  📦 make platform → internal
         │  internal está vacío → no espera 2 h
 14:17  ⏰ → canary (agent-1)
         │    agent-1, en su vuelta horaria: descarga las imágenes
         │    agent-1, en su ventana (21:00–00:00 en Perú): instala el agente
         │  ──── espera 24 h ────
sáb
 14:17  ⏰ ¿cumplió 24 h? por segundos, quizá no
 15:17  ⏰ seguro sí → early
         │
         ├─ si early está VACÍO → 16:17 ⏰ → all (todos)
         │
         └─ si early TIENE clientes ──── espera 48 h ────
lun
 15:17  ⏰ → all (todos)
```

Esas horas son cuándo cada grupo recibe **permiso**. Cada servidor descarga las imágenes en
la hora siguiente e instala el resto esa noche, en su ventana.

En cualquier puerta el guardia puede **frenar**: si un servidor que ya tiene el paquete
falla, el paquete se queda donde está y GitHub manda un correo (ver [El freno](#el-freno)).

### 5. Los comandos

Todos desde la carpeta del agente:

| Comando | En una frase | ¿Cuándo lo usas? |
|---|---|---|
| `make bump VERSION=…` | **Crea un paquete** con un agente nuevo | Cambiaste el código del agente |
| `make platform` | **Crea un paquete** con imágenes nuevas | Construiste imágenes nuevas |
| `make rollout` | **Llama al guardia ahora.** Pasa el paquete solo si ya esperó lo que toca; si ve fallos, lo frena | No esperar al minuto 17: justo después de publicar, cuando acaba de cumplirse un plazo, o para frenar antes |
| `make promote RING=…` | **Lo llevas tú a la puerta que quieras**, sin esperar los plazos | Quieres adelantarlo |
| `make halt` | **Paras el paquete** donde está | Algo va mal |
| `make rollback PLATFORM=…` | **Vuelves a las imágenes** de un paquete anterior. El agente no vuelve atrás: se arregla con otro `make bump` | Las imágenes nuevas rompen algo |

**rollout o promote**: con `rollout` decide el guardia y se respetan los tiempos; con
`promote` decides tú.

```
 el paquete lleva 3 h en canary:

   make rollout          → guardia: "le faltan 21 h, se queda"   (no cambia nada)
   make promote RING=all → tú: "a todos ya"                       (pasa a todos)
```

**Ninguno de los dos instala nada**: solo mueven el permiso. En el día a día solo usas
`make bump` o `make platform`; el guardia hace el resto.

### 6. Para no esperar

| Quieres | Haces | Qué pasa |
|---|---|---|
| Un servidor ya, sin esperar su ventana | **«Actualizar ahora»** en su ficha del panel | Instala en unos minutos |
| Un entorno de Odoo con su imagen nueva | **«Aplicar ahora»** en el panel | Se reinicia con ella |
| Todos con permiso, instalando esta noche | `make promote RING=all` | Cada uno en su ventana |
| Todos ya: un fallo grave | `make promote RING=all URGENT=true MIN=x.y.z` | En menos de una hora, sin ventana. Los entornos de Odoo siguen esperando la suya. `MIN` obliga a todos a pasar de esa versión del agente |

Para un fallo grave, primero se publica el arreglo (`make bump` si está en el agente; build y
`make platform` si está en una imagen; los dos si está en ambos) y después el `promote`. Los
detalles, en [Una actualización de seguridad urgente](#una-actualización-de-seguridad-urgente).

---

## La idea en una página

1. Publicamos una **plataforma**: un documento firmado que dice exactamente qué versión del
   agente, de gitd y de cada imagen de Docker debe correr un servidor.
2. La plataforma avanza por **anillos**: primero nuestros servidores, luego los clientes que
   pidieron ir antes, luego todos. Cada hora un workflow decide si pasa al siguiente.
3. Antes de avanzar pregunta al orquestador si los servidores que ya la tienen están bien. Si
   alguno falló, **se frena sola** y nos avisa.
4. Cada servidor la aplica **en su ventana de mantenimiento** (2 a 5 de la madrugada si nadie
   la cambió desde el panel, en la zona horaria del servidor), pieza por pieza, comprobando cada una y **volviendo atrás solo esa pieza** si falla.
5. Los entornos de Odoo de un cliente **nunca se reinician por sorpresa**: toman su imagen
   nueva en su próximo despliegue, o en la ventana pasadas dos semanas.

No hay que actualizar ningún servidor a mano. Para publicar basta con `make bump`.

---

## Qué se actualiza

| Pieza | Qué es | Quién la cambia | Cuándo |
|---|---|---|---|
| Agente | `/usr/local/bin/dooservice-agent` | El actualizador (root) | Cuando no tiene trabajos, o en su ventana si tiene una |
| gitd | `/usr/local/bin/dooservice-gitd` | El actualizador (root) | Justo después del agente |
| PgDog, Traefik, PostgreSQL | Contenedores compartidos del servidor | El agente | En la ventana, de uno en uno |
| Imágenes de consola | `dooservice-operator:<versión de Odoo>` | El agente | Se descargan cuando llegan; la próxima consola usa la nueva |
| Imágenes de Odoo | `dooservice-odoo:<versión de Odoo>` | El agente | En el próximo despliegue del entorno, o en la ventana a los 14 días |
| Base del agente | `/var/lib/dooservice/agent.db` | El agente al arrancar | Con sus migraciones |

PostgreSQL solo cambia **dentro de su versión mayor** (16.x → 16.y). Pasar de 16 a 17 cambia
el formato de los datos y necesita una migración guiada aparte; el agente se niega a hacerlo
solo y lo reporta.

---

## La plataforma

Es el manifiesto firmado que publica el release en
`https://get.dooservice.sh/agent/manifest.json` (con su firma en `manifest.json.sig`).
Contiene:

- `version`: el agente, con la ruta y el sha256 de su binario.
- `companions.gitd`: el gitd que viaja con él.
- `platform`: el nombre de la plataforma, la fecha y hora en que se firmó
  (`2026.10.09.0450`).
- `images`: cada imagen **por digest** (`repositorio@sha256:…`), no por etiqueta. Una
  etiqueta la puede mover cualquiera que publique en el registro; un digest son exactamente
  esos bytes.
- `ring`, `ring_since`, `canary`, `early`, `rollout_percent`, `halted`: hasta dónde llegó.
- `min_version` y `urgent`: para las actualizaciones de seguridad.

Se firma con ed25519. La clave privada está en el secreto `AGENT_SIGNING_KEY` del repo del
agente; las públicas, en `RELEASE_PUBLIC_KEYS` del core. Quien pueda escribir en el
almacenamiento de descargas sigue sin poder hacer que un servidor instale nada que no hayamos
firmado.

Las imágenes salen de **`platform.toml`**, en la raíz de este repo. Ahí se escriben por
etiqueta (`ghcr.io/dooservice/dooservice-odoo:18.0`) y al firmar cada una se convierte en la
revisión (`18.0-20261010`) y el digest que tiene en ese momento. Si una imagen no existe en el
registro, la plataforma no se firma. Todo sobre las imágenes: [imagenes.md](imagenes.md).

Hay plataforma nueva cuando:

- sale un agente nuevo (`make bump`): **con las mismas imágenes** que la publicada; un
  arreglo del agente nunca cambia una imagen;
- se fijan imágenes nuevas sin cambiar el agente (`make platform`): es lo único que cambia
  imágenes;
- se vuelve a las imágenes de una plataforma anterior (`make rollback`).

Mover una plataforma de anillo o frenarla **no** crea una plataforma nueva: es la misma.

Cada plataforma publicada se guarda firmada en `agent/platforms/<plataforma>.json`, para poder
volver a sus imágenes, y el resumen de su ejecución en GitHub dice qué trae, imagen por imagen.

**El ritmo:** una plataforma de imágenes por semana (o cada dos), releases del agente cuando
hagan falta, urgencias solo por seguridad. Cada plataforma nueva vuelve a empezar por
`internal`: si se publican varias al día, ninguna madura en los anillos.

---

## Los anillos

| Anillo | Quién | Cómo se elige | Tiempo mínimo |
|---|---|---|---|
| `internal` | Servidores de prueba nuestros, **sin clientes** | Variable `AGENT_INTERNAL` | 2 horas |
| `canary` | Servidores nuestros **con clientes reales** | Variable `AGENT_CANARY` | 24 horas |
| `early` | Clientes que quieren las novedades antes | Ellos, con la casilla «Recibir las actualizaciones antes» en la ficha del servidor | 48 horas |
| `all` | Todos los demás | Automático | — |

- `internal` y `canary` se rellenan con **identificadores de servidor** separados por comas,
  sin espacios: `dooservice-agent-1,servidor-pruebas`. El identificador es el que sale en la
  ficha del servidor («Identificador») y en `dooservice-orchestrator fleet`; por defecto, el
  hostname de la máquina.
- Los clientes **nunca** se ponen en esas variables. Un cliente nuevo cae en `all` sin hacer
  nada.
- Un anillo vacío (`internal` sin servidores, por ejemplo) se salta en la siguiente pasada.
- Hoy: `AGENT_INTERNAL` vacío, `AGENT_CANARY=dooservice-agent-1`.

La diferencia entre `internal` y `canary`: si una versión rompe un servidor `internal`, no le
pasa nada a nadie; si rompe uno `canary`, afecta a unos pocos clientes nuestros y lo vemos
nosotros enseguida, antes de que llegue a nadie más.

---

## Cuándo pasa cada cosa

Hay dos relojes.

**1. Cuándo la plataforma pasa de anillo.** El workflow `rollout` corre cada hora, a las :17:

| Momento | Qué pasa |
|---|---|
| `make bump` | Se publica en `internal` |
| +2 h (o la siguiente pasada si `internal` está vacío) | Pasa a `canary` |
| +24 h en `canary`, si todo bien | Pasa a `early` |
| +48 h en `early`, si todo bien | Pasa a `all` |

**2. Cuándo cada servidor la instala.** Estar en el anillo es tener permiso. Cada servidor la
aplica según sus [horarios](#horarios): el agente en cuanto no tiene trabajos (o en su ventana,
si tiene una) y lo que corta servicio en la ventana de mantenimiento, salvo:

- **«Actualizar ahora»** en la ficha del servidor: en unos minutos.
- **Urgente** (`URGENT=true`): el agente y los contenedores compartidos no esperan a la
  ventana; los entornos de Odoo sí. Ver
  [una actualización de seguridad urgente](#una-actualización-de-seguridad-urgente).
- **Por debajo del mínimo** (`MIN=`): se actualiza en cuanto lo ve, tenga la configuración
  que tenga, y el orquestador no le manda más trabajo hasta entonces.

Ejemplo: publicamos el lunes a las 12:00. agent-1 la instala el lunes de madrugada; el
martes a las 12:00 pasa a `early` y esos clientes la instalan esa noche; el jueves a las
12:00 pasa a `all` y el resto la instala esa noche.

---

## El freno

Antes de pasar a otro anillo, el workflow pregunta al orquestador
(`GET /api/v2/platform/rollout/<plataforma>`) cómo están los servidores que la plataforma ya
alcanzó. **La frena** si:

- algún servidor deshizo un paso (una pieza no arrancó y volvió a la anterior),
- más del 5 % se quedó callado (dejó de mandar latidos en el último día),
- sus trabajos fallan más del doble que la semana anterior, con al menos 5 fallos.

Frenar es firmar la misma plataforma con `halted: true`. Desde ese momento no avanza sola; el
workflow falla y GitHub manda el correo. Los servidores que ya la tienen siguen con ella; los
demás siguen con la anterior. Para seguir, una vez entendido el problema:

```bash
make promote RING=early     # el anillo al que tenía que ir
```

Si el arreglo necesita código, se publica una versión nueva (`make bump`) y empieza de cero.

El orquestador solo responde a quien tenga el token: secreto `ROLLOUT_TOKEN` en el repo del
agente, el mismo valor en `[agents] rollout_token` de la configuración del orquestador, y
la variable `ORCHESTRATOR_URL` (`https://api.dooservice.sh/api/v2`). Si falta, la plataforma
se queda donde está sin dar falsas alarmas: el workflow dice que no tiene a quién preguntar.

---

## Qué hace cada servidor, paso a paso

Dos procesos con permisos distintos leen el mismo manifiesto.

**El actualizador** (`dooservice-agent-update`, root, cada hora y cuando se pide desde el
panel) se ocupa de los binarios:

1. Lee el manifiesto y comprueba la firma.
2. Decide si toca: ¿le llegó el anillo?, ¿puede reiniciarse el agente ahora según sus
   horarios?, ¿es urgente?, ¿ya falló aquí
   esta versión?
3. Comprueba que hay al menos 1 GB libre; si no, lo deja para la próxima hora.
4. **Descarga todo antes de tocar nada**: el agente y gitd, verificando su sha256. Si la red
   se corta aquí, no ha cambiado nada.
5. **Espera a que el agente esté libre**, hasta 20 minutos. El agente escribe en
   `/var/lib/dooservice/update/busy.json` lo que está haciendo: trabajos, copias programadas,
   una ronda de la plataforma. Si sigue ocupado, aplaza sin tocar nada. Lo pedido desde el
   panel se reintenta en cuanto acaba esa ejecución, y lo de la ventana, a la hora siguiente.
6. Guarda el agente actual, pone el nuevo, reescribe las unidades de systemd y lo reinicia.
7. Espera hasta 3 minutos a que el agente diga que está sano en la versión nueva. Si no,
   **vuelve a poner el anterior** y no reintenta esa versión solo.
8. Instala gitd y comprueba que responde en su socket en menos de un minuto. Si no, **vuelve
   al gitd anterior**; el agente hace git por su cuenta mientras tanto.
9. Deja su estado en `/var/lib/dooservice-updater/state.json`.

**El agente** (cada hora y al abrirse la ventana de mantenimiento) se ocupa de las imágenes y los contenedores:

1. Lee el manifiesto.
2. Comprueba que hay 5 GB libres.
3. Descarga las imágenes que faltan: las compartidas, las de Odoo de las versiones que usa y
   las de consola de sus entornos de desarrollo. No corta nada.
4. Si el agente todavía no corre la versión con la que vinieron las imágenes, espera.
5. Adopta las imágenes nuevas.
6. En la ventana, cambia PgDog, luego Traefik, luego PostgreSQL. Con cada uno: aparta el
   contenedor viejo, crea el nuevo, comprueba que responde y, si no, borra el nuevo y vuelve
   a poner el viejo tal cual. Uno a la vez, para que un fallo nunca deje dos piezas tocadas.
7. Renueva los entornos de Odoo que toquen (ver abajo).
8. Pone a cada imagen su nombre legible y borra las nuestras que nada usa ni fija; las de la
   plataforma anterior se quedan para poder volver.
9. Lo cuenta todo en cada latido: plataforma aplicada, estado, pieza que falló, qué lo bloquea,
   entornos con imagen pendiente.

Una pieza que se deshizo **no se reintenta** en la misma plataforma, para no cortar el
servicio cada hora. Se vuelve a intentar con la siguiente.

---

## Los entornos de Odoo

Reiniciar el Odoo de un cliente le corta a sus usuarios, así que la imagen nueva se descarga
enseguida pero cada entorno la toma solo en uno de estos momentos:

| Momento | Qué pasa |
|---|---|
| Su próximo despliegue | El despliegue ya reiniciaba; ahora recrea el contenedor con la imagen nueva |
| En la ventana, a los 14 días | Si nadie desplegó, se renueva solo, con copia previa en producción |
| Plataforma urgente | En la siguiente ventana, sin esperar los 14 días; nunca fuera de la ventana |
| A mano | «Aplicar ahora», en los ajustes del entorno |

Si el entorno no arranca con la imagen nueva, vuelve a la que tenía y esa imagen no se le
vuelve a intentar hasta que la plataforma traiga otra. El panel lo muestra en los ajustes del
entorno («no arrancó con la imagen nueva»). «Aplicar ahora» lo vuelve a intentar a propósito.

---

## Comandos

Todos desde la carpeta del agente; usan `gh`.

| Comando | Qué hace |
|---|---|
| `make bump VERSION=1.89.0` | Publica un agente nuevo, con las imágenes de la plataforma publicada: prueba, compila, sube y firma una plataforma nueva en `internal` |
| `make platform` | Plataforma nueva con el mismo agente y las revisiones actuales de `platform.toml` |
| `make rollback PLATFORM=2026.10.09.0737` | Vuelve a las imágenes de esa plataforma, en el anillo al que había llegado la actual |
| `make rollout` | Ejecuta ahora la pasada horaria (avanzar o frenar) |
| `make promote RING=canary` | Mueve la plataforma a un anillo, sin esperar los plazos; también reanuda una frenada |
| `make promote RING=all PERCENT=50` | En `all`, solo a una parte de los servidores (siempre los mismos primero) |
| `make halt` | La frena donde esté |
| `make promote RING=all URGENT=true MIN=1.89.0` | Seguridad: a todos, sin esperar ventana, y nadie por debajo de 1.89.0 |

Antes de `make bump` hay que añadir la sección `## [1.89.0]` al `CHANGELOG.md`, tener todo
subido y nada sin commitear.

---

## Una actualización de seguridad urgente

Para un fallo de seguridad que no puede esperar a los anillos ni a las ventanas.

```bash
make bump VERSION=1.89.0                          # publicar el arreglo (pasa la prueba igual)
make promote RING=all URGENT=true MIN=1.89.0      # a todos, ya
```

Qué hace cada parte:

| Opción | Efecto |
|---|---|
| `RING=all` | Se salta los anillos: llega a todos los servidores a la vez |
| `URGENT=true` | Los servidores con actualización automática la instalan en su próxima hora, sin esperar la ventana; los contenedores compartidos también se cambian sin esperarla |
| `MIN=1.89.0` | Nadie puede quedarse por debajo: un servidor más viejo se actualiza en cuanto lo ve **aunque tenga lo automático apagado**, y el orquestador no le manda más trabajo hasta entonces |

Lo que **no** cambia con `URGENT`:

- Los entornos de Odoo no se reinician fuera de la ventana. La urgencia solo les quita los
  14 días de espera: toman la imagen nueva en la siguiente ventana, o antes si se despliegan
  o alguien pulsa «Aplicar ahora».
- Un servidor con las actualizaciones automáticas apagadas no instala solo por `URGENT`; para
  obligarlo está `MIN=`.
- La prueba antes de publicar se hace igual: una versión urgente rota sigue sin publicarse.

Cuándo llega: en menos de una hora a todos los servidores encendidos con actualización
automática (el actualizador mira cada hora). Los apagados, al encenderse.

Después, la siguiente versión normal (`make bump`) vuelve a ir por anillos.

---

## La prueba antes de publicar

El release (`.github/workflows/release.yml`) no publica nada hasta pasar
`scripts/upgrade_test.sh` en el runner de GitHub, que es una máquina con systemd y Docker:

1. Monta un NATS como el de la plataforma (`scripts/test_nats.sh`): modo operador,
   JetStream, sus streams y credenciales firmadas.
2. Instala el agente que corren hoy los servidores (`agent/latest`), con su usuario, sus
   unidades y su actualizador, y espera a que reporte sano.
3. Prepara la versión nueva y un manifiesto firmado solo para el runner, servido desde ahí.
4. El actualizador **viejo** instala la versión nueva, como hará en cada servidor.
5. Comprueba: versión instalada, que reporta sano, que gitd tiene unidad, está activo y
   escucha en su socket, y que el actualizador nuevo termina sin pasos fallidos.

Si falla, el release se para y no llega a nadie. Así habrían salido antes de publicar los
dos problemas del 9 de octubre: gitd instalado sin su unidad y el error de zlib al terminar.

---

## Configuración

**En GitHub, repo `dooservice/agent`** (Settings → Secrets and variables → Actions):

| Nombre | Tipo | Para qué |
|---|---|---|
| `AGENT_SIGNING_KEY` | Secreto | Firmar el manifiesto |
| `GH_PAT` | Secreto | Leer el core y gitd, que son privados |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | Secretos | Subir a `get.dooservice.sh` |
| `ROLLOUT_TOKEN` | Secreto | Preguntar al orquestador en el freno |
| `R2_BUCKET` | Variable | El almacenamiento de descargas |
| `AGENT_INTERNAL` | Variable | Servidores del anillo `internal` |
| `AGENT_CANARY` | Variable | Servidores del anillo `canary` |
| `ORCHESTRATOR_URL` | Variable | `https://api.dooservice.sh/api/v2` |

**En el orquestador** (`/data/config.toml`):

```toml
[agents]
releases_url = "https://get.dooservice.sh"   # de dónde lee el manifiesto
min_version = ""                             # un mínimo propio, solo puede subir el del manifiesto
rollout_token = "…"                          # el mismo valor que ROLLOUT_TOKEN
```

### Novedades

Cada versión del agente lleva en su `CHANGELOG.md` una sección `### Novedades` para el
cliente, con una línea por cambio y por idioma:

```markdown
## [1.97.0] — 2026-10-09

### Novedades
- es: Configuración de los horarios de actualización de cada servidor desde el panel.
- en: Each server's update schedule can be configured from the panel.

### Changed
- (lo técnico, como siempre)
```

**Cómo se escriben.** Son lo que lee el cliente en su panel, así que van en el tono de unas
notas de versión de una plataforma, no en el de una conversación:

- Impersonal y formal: nada de «tú», «si quieres», «ya no se queda colgado».
- Una línea por funcionalidad o mejora: qué es y qué aporta. «Configuración de los horarios
  de actualización de cada servidor desde el panel». «Mayor estabilidad de…».
- Sin detalles internos: ni ficheros, ni clases, ni workflows, ni versiones del core.
- Lo mismo en las dos lenguas, cada una redactada en su idioma, no traducida palabra por
  palabra.
- Si se corrige el texto de una versión ya publicada, basta con cambiarlo aquí: la siguiente
  firma (una promoción de anillo incluida) lo vuelve a leer.

`make bump` no etiqueta sin ella. Cada build de las imágenes lleva la suya en
`docker-images/CHANGELOG.md`, y el workflow `platform` no firma sin ella. Van firmadas en el
manifiesto, cada uno conserva las anteriores, y el panel muestra a cada servidor solo las que
le llegan, en el idioma de quien mira.

### Horarios

En cada servidor, **desde el panel** (no en `agent.toml`, que ya no los lee y avisa en el log
si todavía tiene `[updates]`):

| Ajuste | Qué decide | Por defecto |
|---|---|---|
| Zona horaria | En qué hora se leen las dos ventanas | La del sistema del servidor |
| Actualizaciones automáticas | Apagadas: solo lo obligatorio (`MIN=`) o lo pedido desde el panel | Encendidas |
| Ventana de mantenimiento | Cambiar PostgreSQL, PgDog y Traefik, y recrear entornos con su imagen nueva | 02:00–05:00 |
| Ventana del agente | Cuándo puede reiniciarse el agente para actualizarse | Ninguna: cualquier hora sin trabajos |

Las ventanas pueden pasar de medianoche (22:00–02:00) y siguen el horario de verano de su
zona. El orquestador las guarda y se las manda al agente, que las deja en
`/var/lib/dooservice/update/schedule.json` para él y para el actualizador; si el servidor
estaba apagado, se las reenvía cuando vuelve. El panel dice si el servidor ya las aplica.

Con las automáticas apagadas tampoco se cambian solos los contenedores compartidos ni los
entornos; las descargas sí. Una plataforma urgente sí cambia PostgreSQL, PgDog y Traefik
fuera de la ventana de mantenimiento; los entornos de Odoo esperan siempre a ella.

---

## Ver cómo va

**El panel**, en la ficha de cada servidor: versión del agente, gitd, la plataforma (al día,
esperando la ventana, qué pieza falló, qué lo bloquea, cuántos entornos tienen imagen nueva)
y la casilla del anillo `early`. En los ajustes de cada entorno, si tiene imagen nueva.

**Todos los servidores a la vez**, en el servidor del orquestador:

```bash
docker exec dooservice-orchestrator dooservice-orchestrator fleet
```

**Avisos por correo** a los administradores del servidor: `update_failed` (el agente volvió
atrás), `platform_step_failed` (una pieza volvió atrás), `platform_behind` (una semana sin
ponerse al día), `agent_outdated` (por debajo del mínimo).

**En un servidor**, si hace falta entrar:

```bash
journalctl -u dooservice-agent-update -n 100   # el actualizador
journalctl -u dooservice-agent -n 200          # el agente y la plataforma
dooservice-agent update status                 # versión, última sana, si volvió atrás
cat /var/lib/dooservice-updater/state.json     # último estado del actualizador
cat /var/lib/dooservice/platform/images.json   # imágenes adoptadas
systemctl status dooservice-gitd
```

**El manifiesto publicado**:

```bash
curl -s https://get.dooservice.sh/agent/manifest.json | python3 -m json.tool
```

---

## Problemas frecuentes

**«La versión no llega a un servidor».** Por orden: ¿le llegó el anillo? (`fleet` dice «not
reached»); ¿está en su ventana?; ¿tiene las automáticas apagadas?; ¿volvió atrás antes de esa versión?
(`update status`); ¿tiene disco? (el panel lo dice en «bloqueada»). «Actualizar ahora» se
salta la ventana y lo de haber vuelto atrás.

**«La actualización está aplazada: busy».** El agente tenía trabajos en marcha. El panel no
deja pedir «Actualizar ahora» mientras el servidor tiene trabajos en cola o en marcha, y el
actualizador espera a que acaben. Si un trabajo se cortó de todos modos (el servidor se
apagó, el agente se cayó), al volver el agente deshace lo que ese trabajo estaba creando y lo
informa como fallido. Los trabajos de un agente anterior a 1.96.0 los cierra el orquestador
con el latido.

**«El rollout se frenó».** El correo de GitHub y el paso «Decide» del workflow dicen por qué y
qué servidores. Mirar ese servidor en el panel y en `journalctl -u dooservice-agent`. Cuando
esté entendido, `make promote RING=<siguiente>`.

**«Una pieza volvió atrás»** (`platform_step_failed`). Todo sigue funcionando con la anterior
y no se reintenta en esta plataforma. Ver en `journalctl -u dooservice-agent` qué contestó la
pieza. Se reintenta sola con la próxima plataforma.

**«PostgreSQL necesita una migración guiada».** La plataforma fija otra versión mayor de la
que tienen los datos. El agente no lo hace solo. Hay que programarlo con el cliente.

**«El release falló en la prueba de actualización».** No se publicó nada. El log del paso
«Upgrade test» trae el journal del agente o de gitd. Se arregla, se sube y se vuelve a
etiquetar la misma versión (no llegó a publicarse).

**«`git push` rechazado por `workflow`».** El token de `gh` necesita ese permiso para tocar
`.github/workflows`: `gh auth refresh -h github.com -s workflow`, y git tiene que usar `gh`
como credencial (`gh auth setup-git`).

---

## Reglas para no romper a nadie

Un servidor puede tardar días en actualizarse: está apagado, su ventana es de noche, tiene lo
automático apagado. El orquestador tiene que seguir trabajando con él.

- El orquestador trabaja con **la plataforma actual y la anterior**.
- En el protocolo y en el manifiesto solo se **añaden** campos, siempre con valor por
  defecto. Nunca se cambia el significado de uno que ya existe. Un agente viejo ignora lo que
  no conoce.
- Lo nuevo se anuncia como **capacidad** en el latido (`platform/1`, `operator/18.0`…) y el
  panel solo lo ofrece donde existe.
- Un cambio que rompe va en tres pasos: una plataforma trae lo nuevo junto a lo viejo, la
  siguiente lo usa por defecto, y una tercera retira lo viejo con `MIN=`, avisando antes en el
  panel a quien siga por debajo.

---

## La base de datos del agente

`/var/lib/dooservice/agent.db` tiene migraciones, como el orquestador
(`dooservice_db_agent/migrations/` en el core). El agente las aplica al arrancar.

- Para un cambio en los modelos del agente: en el core,
  `make agent-migration NAME=lo_que_cambia`, revisar la migración generada y commitearla.
- Una base anterior a las migraciones recibe las tablas que le falten y se marca con la
  migración inicial, sin ejecutarla.
- El binario del agente las incluye por `collect_submodules` en `dooservice-agent.spec`:
  Tortoise las busca al arrancar y PyInstaller no puede verlo solo.

---

## Las imágenes de Docker

Están en su propio documento: [imagenes.md](imagenes.md). Lo esencial:

- Cada build pone a todas sus imágenes una **revisión**, su fecha: `18.0-20261010`. No se
  mueve nunca.
- Construir no manda nada a ningún servidor: llegan con `make platform`.
- En un servidor cada imagen está disponible, adoptada, en uso, anterior o sobrante, y se ve
  siempre por su revisión. `dooservice-agent images` lo enseña e `images clean` borra lo que
  sobra. **Nunca `docker prune`.**

---

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Manifiesto, anillos, firma | core: `dooservice_transport/manifest.py`, `platform.py`, `signature.py` |
| Estado de plataforma en el latido | core: `dooservice_transport/protocol/server_state.py` |
| Convergencia de imágenes y contenedores | core: `dooservice_sdk/platform/` |
| Migraciones de la base del agente | core: `dooservice_db_agent/migrations/`, `db.py` |
| Actualizador (root) | agente: `src/dooservice_agent/updates/` |
| Vigilante de plataforma | agente: `src/dooservice_agent/daemon/platform.py` |
| Firmar, anillos, freno | agente: `scripts/sign_release.py`, `manifest_writer.py`, `release_rings.py`, `rollout.py`, `platform_images.py` |
| Prueba de actualización | agente: `scripts/upgrade_test.sh`, `scripts/test_nats.sh` |
| Workflows | agente: `.github/workflows/release.yml`, `platform.yml`, `promote.yml`, `rollout.yml` |
| Imágenes fijadas | agente: `platform.toml` |
| Estado por servidor, `early`, freno, `fleet`, avisos | orquestador: `modules/agents/` (`platform.py`, `rollout.py`, `settings.py`, `fleet.py`), `modules/alerts/detector.py` |
| «Aplicar ahora» en un entorno | orquestador: `modules/environments/image_router.py` |
| Panel | app: `modules/agents/components/agent_platform.tsx`, `modules/environments/components/odoo_image_card.tsx` |
| Construcción de imágenes | docker-images: `*/build.sh` |
