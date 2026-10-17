# gitd en los servidores de dooservice

[gitd](https://github.com/dooservice/gitd) guarda las copias locales de los repositorios
de git: un **pool** por repositorio y los **workspaces** de cada entorno, que toman sus
objetos del pool. gitd es genérico y no sabe nada de dooservice. Todo lo que es de
dooservice (rutas, usuario, servicio, qué credencial abre cada repositorio) lo decide y lo
escribe este agente. Este documento cuenta cómo.

El diseño de gitd en sí está en su
[`docs/DESIGN.md`](https://github.com/dooservice/gitd/blob/main/docs/DESIGN.md).

## Instalación

- **Binario.** `platform.toml` → `[gitd] version` fija la versión. El release del agente
  descarga `gitd-linux-amd64` de ese release de gitd, comprueba su checksum, lo publica
  junto al suyo como `dooservice-gitd` y lo nombra, con su hash, en el **mismo manifiesto
  firmado**. El actualizador lo instala en `/usr/local/bin/dooservice-gitd` cuando cambia
  su hash, reinicia el servicio y vuelve al anterior si el nuevo no responde
  ([actualizaciones.md](actualizaciones.md)).
- **Servicio.** `agent install` escribe `dooservice-gitd.service`
  (`templates/dooservice-gitd.service`): el mismo usuario que los archivos de los entornos
  (`dooservice`), `ProtectSystem=strict`, `PrivateTmp` y escritura solo en su estado y en
  sus roots.
- **Configuración.** `agent install` escribe `/etc/dooservice/gitd.toml` a partir del
  directorio de datos del agente:

  ```toml
  socket = "/run/dooservice/gitd.sock"
  state = "/var/lib/dooservice/gitd"
  roots = ["/var/lib/dooservice/projects"]
  ```

  El resto de claves toma el valor por defecto de gitd. El socket va **siempre escrito**:
  el valor por defecto de gitd es `/run/gitd/gitd.sock`, que el servicio no puede crear.
  Como el actualizador ejecuta `agent install` antes de instalar el gitd nuevo, un servidor
  ya tiene el socket en su configuración cuando le llega un gitd que no lo da por hecho.

## Rutas

```
/var/lib/dooservice/projects/<project>/<env>/addons            (el repositorio del proyecto)
/var/lib/dooservice/projects/<project>/<env>/extra-addons/<x>  (los addons añadidos)
```

## Credenciales

Cada petición lleva sus credenciales, cada una ligada a un prefijo de URL. gitd usa la más
específica que abre el repositorio y solo esa. El agente elige cuál según lo que GitHub
dice del repositorio:

| Repositorio | Credencial | Transporte |
|---|---|---|
| Público | La clave del proyecto (prefijo vacío) | SSH |
| Privado, administrado por la cuenta | Su propia deploy key | SSH |
| Privado, la cuenta solo es colaboradora | El token de la cuenta | HTTPS |

Las deploy keys son las que genera el agente, y el token es el OAuth de la cuenta
conectada.

## El cliente

El agente habla el protocolo Connect en JSON sobre `httpx`, que ya trae y que habla con
sockets Unix sin nada más. Una llamada unaria es un POST, y un stream de servidor es un
POST cuya respuesta es una secuencia de mensajes JSON con su longitud delante. Así el
binario del agente no carga un stack de gRPC, y los mensajes son structs `msgspec` que
copian el `.proto` (`dooservice_git.gitd.GitdClient`). `ServerService.Info` dice si el gitd
instalado es compatible.

## Transición y clones existentes

El agente usa gitd cuando responde y su versión es compatible. Si no, hace el git él
mismo, como antes. Un ajuste del agente fuerza una cosa u otra. Los clones que ya existían
se adoptan (`Adopt`) la primera vez que se tocan.

## Consolas

Una consola de operador monta la copia de trabajo en lectura y escritura y corre git
dentro, así que también monta el directorio de pools en solo lectura en la misma ruta. Al
cerrarse la consola, el guardián de la copia de trabajo del agente quita el enlace de la
copia a su pool y lo vuelve a escribir a partir de lo que el agente sabe: el repositorio
del que dice que es la copia, el pool de ese repositorio y el `shallow` del propio pool.
Nunca a partir de lo que dejó la consola. El enlace de un submódulo solo se conserva
cuando apunta a un pool real, que la consola solo podía leer.

## Publicar

`Publish` sube lo que una consola commiteó en un entorno de desarrollo a una rama nueva.
Después el agente abre los pull requests, con títulos que escribió un agente de IA en la
consola o, si nadie lo hizo, hechos a partir de los asuntos de los commits nuevos que
devuelve gitd. `dooservice publish` en la consola y el botón del panel van por el mismo
camino. El orquestador solo decide quién puede, y solo en entornos de desarrollo: nada
llega a un entorno hasta que se fusiona un pull request.

## Errores y salud

- El agente convierte el motivo de cada fallo de gitd (`AUTH_REQUIRED`, `NOT_FOUND`,
  `BUSY`…) en un código que el panel ya sabe decir en el idioma del usuario.
- Cada heartbeat dice si gitd está instalado, qué versión responde y cuánto disco ocupan
  sus pools, y la página del servidor en el panel lo muestra. Un gitd que no responde se
  muestra, pero no dispara alarmas: mientras tanto el servidor hace su git él mismo.
- Un servidor sirve a un solo cliente, así que un pool nunca mezcla credenciales de
  clientes distintos.
