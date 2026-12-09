# dooservice agent

The daemon that runs on a customer's server and turns it into somewhere Odoo can
live. It takes its orders from the orchestrator over NATS, runs the instances in
Docker, and reports back. It ships as a single compiled binary: nothing to
install on the server, no Python runtime, no dependencies to keep in step.

| Repo | Description |
|---|---|
| [`dooservice/agent`](https://github.com/dooservice/agent) | **This repo** — the daemon on each server |
| [`dooservice/relay`](https://github.com/dooservice/relay) | The public endpoint that carries traffic into private servers |
| [`dooservice/orchestrator`](https://github.com/dooservice/orchestrator) | Central API server |
| [`dooservice/core`](https://github.com/dooservice/core) | Shared SDK, models, transport, protocol |

---

## Contents

- [What it does](#what-it-does)
- [Install](#install)
- [Claiming a server](#claiming-a-server)
- [What it runs](#what-it-runs)
- [CLI](#cli)
- [Configuration](#configuration)
- [Jobs it answers](#jobs-it-answers)
- [Updates](#updates)
- [Development](#development)

---

## What it does

```
Dashboard (React)
    └── REST / WebSocket ──► Orchestrator (FastAPI)
                                └── NATS JetStream ──► Agent (one per server)
                                                        ├── Docker
                                                        ├── Postgres + PgDog
                                                        ├── Traefik
                                                        └── Backups (S3 or local disk)
```

One agent runs one server. It listens on its own subject — never a shared queue,
because every server belongs to one organization — runs what it is told, and
sends a heartbeat every 30 seconds with uptime, CPU, memory and disk.

What it deliberately does **not** hold: no DNS credentials, no backup storage
keys, no certificate authority account. Those belong to the orchestrator, which
creates the records and hands out upload URLs, so there is nothing on the
customer's machine to leak or rotate.

## Install

The dashboard shows the line to paste, with a token already in it. On a server
the internet can reach:

```bash
curl -fsSL https://get.dooservice.sh/install.sh | sudo bash -s -- \
  --token <token> --orchestrator https://api.dooservice.sh
```

On a machine inside somebody's own network — an office server, a NAS, a laptop —
add `--private`. What changes is the address it reports: a public server reports
the one the internet sees, a private one the address it has on its own network,
and asking the internet about that returns the router the whole office shares.

```bash
curl -fsSL https://get.dooservice.sh/install.sh | sudo bash -s -- \
  --token <token> --orchestrator https://api.dooservice.sh --private
```

On **Windows** there is a script of its own, which sets up WSL first: anything
listening inside WSL is invisible to the rest of the network until Windows is
told otherwise, and that cannot be arranged from Linux.

```powershell
$env:DOOSERVICE_TOKEN="<token>"
$env:DOOSERVICE_ORCHESTRATOR="https://api.dooservice.sh"
irm https://get.dooservice.sh/install-wsl.ps1 | iex
```

**Requirements:** Ubuntu 24.04 or newer, x86_64, root. Docker is installed if it
is missing. Ports 80 and 443 have to be free.

The installer asks nothing. Everything it needs it either detects — the address,
the region from the timezone, the name from the hostname — or already knows.

| Option | |
|---|---|
| `--token` | Enrollment token from the dashboard. Single use |
| `--orchestrator` | Where the orchestrator answers |
| `--nats` | The bus. Defaults to the platform's |
| `--name` | This server's name. Defaults to the hostname |
| `--region` | Defaults to the machine's timezone |
| `--ip` | The address its instances answer on. Defaults to detected |
| `--private` | This server lives on a private network |
| `--agent-version` | Pin a version instead of the current one |
| `--uninstall` | Remove the service, the binary and the configuration |
| `--purge` | With `--uninstall`, also delete every instance and its data |

Servers keep themselves up to date — the agent, gitd, the images and the shared
containers — ring by ring, in their maintenance window. How, when, and what to do when it
stops: [docs/updates.md](docs/updates.md). By hand, an agent from before
1.85.0 can still be updated with:

```bash
curl -fsSL https://get.dooservice.sh/update.sh | sudo bash
```

## Claiming a server

The orchestrator registers any agent that sends a heartbeat but leaves it
**unclaimed** — a heartbeat proves a server exists, never who owns it. An
unclaimed server hosts nothing.

The installer claims it for you. By hand:

```bash
dooservice-agent enroll --token <token> --orchestrator https://api.dooservice.sh
```

The token is spent by the first successful call and the result is written to
`enrollment.json`, so a restart never replays a spent one. What comes back is a
NATS identity of this server's own, and the domain it serves.

Pass `--name` when two machines could share a hostname. The claim decides the
identity the credentials are issued for, so a server claimed under one name and
then run under another connects and is refused every subscription.

## What it runs

Three containers, shared by every instance on the server:

- **Postgres**, sized from the machine's memory at install time.
- **PgDog**, a connection pooler in session mode — Odoo needs `LISTEN/NOTIFY`
  and long polling, which transaction mode breaks.
- **Traefik**, which serves every instance's domain and holds its certificates.

On a **private** server the certificates cannot come from an HTTP challenge —
nothing outside can reach it to answer one — so the orchestrator proves the name
over DNS and sends the certificate down. The private key is made here and never
leaves.

A private server can also have one of its projects **published on the internet**.
The agent opens a WireGuard tunnel outward to a relay, which forwards traffic in
by name without ever opening it. Nothing dials inward, so no port is opened on
the customer's router. Creating that interface is why the service holds
`CAP_NET_ADMIN` — one capability, rather than running as root.

## CLI

```
dooservice-agent serve       [--config PATH]   the daemon itself
dooservice-agent enroll      --token … --orchestrator …
dooservice-agent agent       install|start|stop|restart|status|logs|enable|disable
dooservice-agent bootstrap   configure|start|stop|status|rebuild|destroy
dooservice-agent pg          start|stop|status|rebuild|destroy
dooservice-agent pgdog       start|stop|status|rebuild|destroy
dooservice-agent proxy       start|stop|status|show|rebuild|destroy
```

`rebuild` recreates a container with the current configuration and keeps its
data; `destroy` removes the container and keeps the volume. Neither touches an
instance's database.

## Configuration

Written by the installer to `/var/lib/dooservice/agent.toml`, mode `600`, and
read in this order: `--config`, then `DOOSERVICE_AGENT_CONFIG`, then that path.
[`agent.example.toml`](agent.example.toml) has every option with its comments.

What is **not** in it, and why: the domain this server serves, the email for
certificates, DNS credentials and backup storage keys. All of that belongs to
the platform; it arrives from the orchestrator at enrollment and again over NATS
whenever it changes. A provider token used to sit in this file, in the agent's
own database and in a container's environment — on hardware its customer has
root on. It does not any more.

## Jobs it answers

| Area | |
|---|---|
| Projects | `project.create`, `project.delete`, `query.projects` |
| Environments | `env.provision`, `env.clone`, `env.start`, `env.stop`, `env.delete`, `env.rebuild`, `env.rollback`, `env.logs`, `env.update_workers`, `env.update_backup_policy`, `query.environments` |
| Git | `git.pull`, `project_key.setup`, `submodule.sync`, `submodule_key.setup`, `submodule_key.delete` |
| Domains | `domain.set`, `domain.remove`, `domain.verify` |
| Proxy | `proxy.configure`, `proxy.certificate_request`, `proxy.certificate` |
| Tunnel | `tunnel.key`, `tunnel.connect`, `tunnel.disconnect`, `query.tunnel` |
| Backups | `backup.create`, `backup.restore`, `backup.retention`, `backup.multipart.complete` |
| Console | `console.open`, `console.close` |
| Health | `query.db_health`, `query.deployments`, `query.backups` |
| Credentials | `nats_credentials.set` |

## Updates

Releasing, rings, the hourly rollout and its brake, urgent security updates, what each
server does step by step, and where to look when something goes wrong:
[docs/updates.md](docs/updates.md). The platform's Docker images — revisions,
building, pinning, their life on a server and `dooservice-agent images`:
[docs/images.md](docs/images.md).

## Development

```bash
make install      # dependencies
make test         # the suite
make lint         # ruff
make agent-build  # the standalone binary, via PyInstaller
```

Releases are cut with `make bump VERSION=x.y.z`, which requires a matching entry
in [`CHANGELOG.md`](CHANGELOG.md), the technical history, and in
[`RELEASE_NOTES.md`](RELEASE_NOTES.md), what the panel tells people in each language. Pushing the tag builds the binary and
publishes it, with the installer, to `get.dooservice.sh`.

## License

Copyright (C) 2024-2026 Dooservice.

Licensed under the [GNU Affero General Public License v3.0 or later](LICENSE)
(`AGPL-3.0-or-later`). You may use, study, change and share it. If you run a changed
version as a service that others reach over a network, you must offer them its source
under the same license. Open on purpose: this runs with privileges on machines their owners
administer, and code that does that should be readable by the people taking the risk.

"Dooservice" and its logo are trademarks and are not covered by the license: see
[TRADEMARK.md](TRADEMARK.md). Contributions require the [Contributor License Agreement](CLA.md).
