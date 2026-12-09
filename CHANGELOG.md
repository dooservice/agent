# Changelog

All notable changes to `dooservice-agent` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/). What the panel tells people about each release, in
each language, is in [RELEASE_NOTES.md](RELEASE_NOTES.md).

## [Unreleased]

## [1.150.0] — 2026-12-09

### Removed
- The tunnel to a relay: no server ever opened one. The installer and the updater no longer
  install `wireguard-tools`, and the service no longer holds `CAP_NET_ADMIN`. Core 3.61.0.

### Security
- filelock 4.4.1, for its advisories.

## [1.149.0] — 2026-12-09

### Changed
- gitd 1.0.0.
- The CLA reads the same in every repository of the organization, and the images' notes come
  from docker-images' RELEASE_NOTES.md.

## [1.148.0] — 2026-12-09

### Security
- A server answering to another orchestrator, installed on its own, is never in `canary` or
  `early`, whatever its name: it takes a platform once it reaches everybody, and "Update now"
  does not skip the ring there. The signed manifest names its `fleet`, from `[rings] fleet` in
  `platform.toml`. Core 3.60.1.

## [1.147.0] — 2026-12-09

### Changed
- A new server is installed to reach NATS encrypted, at `tls://nats.dooservice.sh:4443` through
  the proxy, instead of plain text on 4222. Servers already enrolled moved there when their
  identity was renewed.
- Contributions require the Contributor License Agreement (CLA.md), and the Dooservice name and
  logo follow the trademark policy (TRADEMARK.md).
- The notes the panel shows for each release, in every language, moved from this changelog to
  RELEASE_NOTES.md; this changelog is English and technical only.
- The documentation is in English: `docs/updates.md`, `docs/images.md` and `docs/gitd.md`.

## [1.146.0] — 2026-12-02

### Security
- Core 3.59.0: a database nobody gave an administrator password for gets a random one, never `admin`; dnspython 2.9.2.

## [1.145.0] — 2026-11-23

### Fixed
- Core 3.58.0: backups before a renewal or rebuild are not manual ones, and a role with grants elsewhere no longer stops a project's removal.

## [1.144.0] — 2026-11-23

### Security
- Core 3.57.0: each environment on a network of its own. At start the agent puts the pooler and the proxy on every one and removes those of environments that are gone.

## [1.143.0] — 2026-11-22

### Security
- Core 3.56.0: Traefik reads Docker through a read-only proxy, `docker-api`, pinned in the platform.

## [1.142.0] — 2026-11-22

### Security
- Core 3.55.0: a console mounts only the git pools its project can read.

## [1.141.0] — 2026-11-22

### Fixed
- Core 3.54.0: backups check they fit, and each role has a ceiling of temporary files.
- The heartbeat reports the fuller of the system disk and the one Docker keeps its data on.

## [1.140.1] — 2026-11-22

### Fixed
- The agent's start reaches the database isolation of core 3.53.0. 1.140.0 was tagged with a wrong attribute; its build failed and it was never published.

## [1.140.0] — 2026-11-22

### Security
- Core 3.53.0: Odoo confined, with a ceiling of processes, and each database open only to its own role; the agent closes the existing ones when it starts.

## [1.139.1] — 2026-11-22

### Fixed
- Core 3.52.1: a dump's grants to a role that is not there no longer fail a restore or its test.

## [1.139.0] — 2026-11-23

### Security
- Core 3.52.0: `odoo.conf` read only in the container and handled without following links, restore tests in a sealed PostgreSQL, and Connect links bound to one environment.

### Fixed
- Core 3.52.0: restores load beside the real data and swap in only when whole, also from Odoo zips, and backups with pgvector restore.

## [1.138.3] — 2026-11-18

### Security
- dnspython 2.9.2 (GHSA-vvf4-9x63-8xvv).

## [1.138.2] — 2026-11-18

### Fixed
- Core 3.51.2: `limit_memory_soft` and `limit_memory_hard` back at Odoo's 2048 and 2560 MB, which are measured in virtual memory. Every `odoo.conf` is written again at start.

## [1.138.1] — 2026-11-13

### Fixed
- Core 3.51.1: an instance that failed stays failing through its own restart until it answers well for three minutes.

## [1.138.0] — 2026-11-13

### Added
- Core 3.51.0: `query.db_health` also reports the statements that took the database's time and the large tables read without an index.

## [1.137.0] — 2026-11-13

### Added
- Core 3.50.1: Odoo's own memory limits and a CPU ceiling per instance, connections that add up, PostgreSQL sized from the machine with slow queries visible, settings of the shared containers applied in the maintenance window, requests per instance from the access log, restarts of what stops answering, pgdog asked for a query, and production deployments that go back by themselves.
- At start the agent makes sure of PostgreSQL's extensions: `pg_stat_statements`, and `unaccent` and `pg_trgm` for new databases.

### Changed
- Nightly backups spread over 50 minutes after 03:00, each environment always at its own minute.
- The installer and the configuration template no longer write PostgreSQL's memory, `max_connections` or pgdog's timings: the agent works them out, and the template's one-hour `server_lifetime`, which cut websockets, is gone.

## [1.136.0] — 2026-11-13

### Added
- Core 3.49.0: each environment's container state, health, restarts, last OOM kill, memory and CPU on every heartbeat.
- The heartbeat carries `infrastructure`: Postgres, pgdog and Traefik with their health. A failure to read them costs that field, never the heartbeat.

## [1.135.0] — 2026-11-10

### Added
- Core 3.48.0: `workspace.*`, an AI agent's workspace of a development environment's repository on a branch of its own, published with a pull request. The agent announces `workspaces/1`; it needs gitd 0.15.1, which this platform carries.

## [1.134.1] — 2026-11-10

### Changed
- gitd 0.11.0 → 0.15.1 in `platform.toml`. The contract only grew (`PrepareRequest.new_branch`, `UpdateRequest.merge`, an empty `PublishRequest.branch`, `WorkspaceService.List`, `REASON_CONFLICT`); nothing changes on Linux for what the agent already asks, and `gitd serve` reads the same files.

## [1.134.0] — 2026-11-09

### Added
- Core 3.47.0: `query.odoo`, one ORM operation in an environment's Odoo as its admin user, rolled back unless a call is committed and never committed on production. The agent announces `odoo/query`.

## [1.133.1] — 2026-11-01

### Security
- certifi 2026.10.23 and dnspython 2.9.1 in the binary, past their advisories; filelock, virtualenv and setuptools in the tooling.

## [1.133.0] — 2026-11-01

### Changed
- Core 3.46.0: the replies to the orchestrator's queries are typed, with the shared vocabulary of states, and leave out what the orchestrator never read (passwords, container ids, configuration snapshots).

## [1.132.0] — 2026-11-01

### Changed
- **Needs core 3.45.0**. A failed job and a refused
  query carry a failure code and its params beside the English detail (`JobFailures.of`); the
  orchestrator and the panel read the detail alone from older agents.

## [1.131.0] — 2026-10-31

### Security
- **Core 3.44.0.** The agent makes and keeps its own NATS key: on first start it renews with
  its current identity, signed, sending its new public key, and receives a JWT only; renewal
  is checked every hour.
- It dials the NATS address the orchestrator hands over (kept as `nats.url`, e.g.
  `tls://nats.dooservice.sh:4443`, TLS-first with a verified certificate) for 20 s, then falls
  back to the address in `agent.toml`; it announces `nats/tls` when encrypted.
- Backup and filestore requests are signed with its key.
- An unreadable key is logged instead of stopping the agent.

## [1.130.2] — 2026-10-31

1.130.0 and 1.130.1 were tagged but never published: their release stopped at lint.

### Changed
- **Core 3.43.1**: a pull request's words come from dooservice/locales, every language
  complete.
- The binary ships every file of the sdk's `locales` submodule.
- The release notes ask for a line per change and language.

## [1.129.0] — 2026-10-31

### Changed
- **Core 3.42.0**: a pull request's description in the publisher's language, from one
  catalog file per language; the console gets `DOOSERVICE_PULL_TEMPLATE`.
- The binary ships `dooservice_sdk/code/locales/*.toml`.

## [1.128.0] — 2026-10-31

### Changed
### Changed
- **Core 3.40.0**: gitd opens all the pull requests of a publication; one branch per console
  session; title and description required; `published` event for the panel.
- **gitd 0.11.0**: pull requests for submodules, publishing by updating the branch and its
  pull request.

## [1.127.0] — 2026-10-28

### Security
- **Core 3.39.0**: `admin_passwd` sealed in every `odoo.conf` instead of leaving `admin`.

## [1.126.0] — 2026-10-27

### Changed
- **Core 3.38.0**: projects and environments are deleted step by step, without stopping at a
  stopped Postgres or pgdog.
- The heartbeat reports the last finished backup.

## [1.125.0] — 2026-10-18

### Changed
- **Core 3.37.0.**
- Announces `backup/export` and carries the programs the backup runs inside the Odoo
  container.
- The hourly round removes the backups of environments deleted more than a month ago.

## [1.124.1] — 2026-10-18

### Changed
- **Core 3.36.1.**
- **gitd 0.10.0** (was 0.5.0). The contract only grew; it brings the publishing rules the
  console uses. Without `gitd-mount`, workspaces are still made as before.

## [1.124.0] — 2026-10-17

### Changed
- **Core 3.36.0.**

## [1.123.0] — 2026-10-17

### Changed
- **gitd 0.5.0.** gitd no longer carries anything from dooservice: its default socket is
  `/run/gitd/gitd.sock`, so `agent install` now writes `socket` in
  `/etc/dooservice/gitd.toml`, taken from `sdk.gitd_socket`. The updater rewrites it before
  installing the new gitd, so no server looks for it anywhere else. The release downloads
  `gitd-linux-amd64` (previously `dooservice-gitd-linux-amd64`) and still publishes it as
  `dooservice-gitd`. gitd also reads from GitLab (with subgroups), Bitbucket, Gitea, Forgejo
  and self-hosted servers, also over SSH on another port.
- **docs/gitd.md.** How the agent uses gitd: installation, paths, credentials, consoles,
  publishing and health, which used to be in gitd's design document.

## [1.122.1] — 2026-10-17

### Changed
- **Core 3.35.1.**

## [1.122.0] — 2026-10-17

### Removed
- **Core 3.35.0.** The agent stops handling `business.*` jobs, announcing `business/1` and
  running the layer's nightly round. The `bridge` command is removed, along with what the
  binary packaged for the bridge and a hidden import of a module that no longer existed
  (`dooservice_sdk.proxy.traefik`).

## [1.121.2] — 2026-10-16

### Changed
- **Core 3.34.2.** The model's replies are fitted to the requested shape before being read.

## [1.121.1] — 2026-10-16

### Changed
- **Core 3.34.1.** What the platform decides in a record is discarded from the model's reply
  before it is read.

## [1.121.0] — 2026-10-16

### Changed
- **Core 3.34.0.** The agent handles `business.*` jobs and announces `business/1`; the
  nightly round is run by `BusinessNightly` and restarts the environments with a
  configuration written for the window. `brain/ask`, `assistant/config`, `brain/build` and
  `brain/automate` are no longer announced.

## [1.120.1] — 2026-10-16

### Changed
- **Core 3.33.1.**

## [1.120.0] — 2026-10-16

### Added
- **Core 3.33.0.** Handles `collector.run` and announces `collector/1`.

## [1.119.1] — 2026-10-16

### Fixed
- **Core 3.32.1.** The proxy uses the status page only when its file has been written.

## [1.119.0] — 2026-10-15

### Added
- **Core 3.32.0.** The assistant's replies carry their pieces (`cards`) and ratings are
  stored as `feedback` memory.

## [1.118.1] — 2026-10-15

### Fixed
- **Core 3.31.1.**

## [1.118.0] — 2026-10-15

### Added
- **Core 3.31.0.** Handles `platform.apply_shared` and announces `platform/apply-shared`; it
  waits for its job queue if a previous connection still holds it.

## [1.117.0] — 2026-10-15

### Added
- **Core 3.30.0.** The agent starts the `dooservice-status` container and writes the record
  for each address (`StatusPages`); it announces `status_pages/1`.

## [1.116.0] — 2026-10-15

### Added
- **Core 3.29.0.** The agent asks the orchestrator for the Connect public key at start and
  every hour (`ConnectKey`) and writes it to every environment; it announces `connect/1`.

## [1.115.1] — 2026-10-15

### Fixed
- **Core 3.28.1.** The heartbeat measures the environments' images again every time
  (`PlatformWatcher.live_state`); if Docker does not respond, it sends those from the last
  round.

## [1.115.0] — 2026-10-15

### Changed
- **Core 3.28.0.** Usage reading by grouped counts and evidence-based writing.

## [1.114.0] — 2026-10-15

### Added
- **Core 3.27.0**: `assistant.configure` and `brain.build` jobs.
- Always announces `brain/ask` and `assistant/config`, and `brain/build` and `brain/automate`
  with the consoles, which is where the operator's images are. Core 3.27.0 also brings
  `brain.propose` and `brain.proposal`.

## [1.113.1] — 2026-10-15

### Fixed
- `HeartbeatSender.capabilities` announces `BACKUP_HISTORY`, `BACKUP_VERIFY`,
  `BACKUP_ORIGIN`, `CLONE_FROM_BACKUP`, `RESULTS`, `PLATFORM`, `SCHEDULE` and `TAKE_NOW`
  again; the switch to `AgentCapability` in 1.113.0 had dropped them. New test in
  `tests/test_heartbeat_capabilities.py`.

## [1.113.0] — 2026-10-15

### Added
- **Core 3.25.0.** Nightly reading of the brains in the maintenance window
  (`BrainNightly`), and the `brain.*` jobs. The binary includes `dooservice_sdk.brain`.

### Changed
- One `constants.py` per package; the capabilities it announces are `AgentCapability`. The
  commands use the package's `DEFAULT_CONFIG_PATH` and `TEMPLATES_DIR` instead of copies.

## [1.112.0] — 2026-10-14

### Changed
- No loose functions: the commands, the daemon, the network, enrollment and credential
  renewal live in classes (`PgCommands`, `AgentDaemon`, `ServerAddress`…), and so do the
  release scripts (`ReleaseSigning`, `RolloutAdvance`). The console script is
  `dooservice_agent.cli:AgentCli.main`; the commands do not change.

## [1.111.1] — 2026-10-14

### Fixed
- **Core 3.24.1.** Before connecting, the restore test sets the superuser password to the
  configured one, through the container's local socket.

## [1.111.0] — 2026-10-14

### Fixed
- **Core 3.24.0.** `gitd.history` was always discarded when a console returned its working
  copy.

### Changed
- Core 3.24.0: no loose functions or regular expressions; `Subjects`, `CredentialsFile` and
  the other new classes replace module functions.
- GitHub Actions up to date: `checkout` v7, `setup-uv` v10.3.0, `action-gh-release` v3.

## [1.110.0] — 2026-10-14

### Security
- **Core 3.23.0.** No known PostgreSQL superuser password: if the configuration does not
  have one, the server generates a random one and stores it in
  `{data_dir}/secrets/postgres-superuser` (0600). The `agent.toml` template the agent copies
  when there is no configuration no longer carries `change_me`.

### Changed
- The heartbeat measures the server with `ServerMetrics` (`daemon/metrics.py`) instead of a
  tuple of nine values; the backup round receives its maintenance through a protocol.
- **Zero lint, type and format warnings** in `src`, `tests` and `scripts`, without silencing
  anything; own types for `nkeys`. `make check` runs lint, format, types and tests, and the
  CI of every push and of the release run exactly that.

## [1.109.0] — 2026-10-13

### Fixed
- Core 3.22.2: the restore test does not count the `SET transaction_timeout` that `pg_dump`
  18 from the Odoo images writes and that PostgreSQL 16 does not know.

## [1.108.0] — 2026-10-13

### Fixed
- **gitd 0.4.1.** When updating an environment, the `git fetch` from the repository's pool
  also tried to fetch the submodules whose pinned commit changed (`on-demand`, which is what
  git does by default), and their pools did not have that commit yet: gitd fetches them right
  afterwards. The fetch failed with "Errors during submodule fetch" and the second attempt
  passed because the branches had already moved. It no longer enters the submodules.
- **Core 3.22.1.** A failure that is not an access failure names the repository and what git
  said, instead of blaming the project's key.

### Changed
- Core 3.22.0. When signing a platform, `scripts/release_rings.py` no longer writes
  `internal_servers` in the manifest, and the `internal` ring no longer exists: the first one
  is `canary`.

## [1.107.0] — 2026-10-13

### Changed
- Core 3.21.0.
- `platform.toml` has `[preview] odoo`, the versions Odoo has not released yet; signing the
  platform refuses if one has no image.

## [1.106.0] — 2026-10-13

### Changed
- `PlatformWatcher.first_platform`: with no platform and no environments, the round counts as
  reached and inside the window.
- `install.sh`: `detect_region` leaves `UTC` and the `Etc/*` zones empty.

## [1.105.0] — 2026-10-12

### Added
- Core 3.20.0. Announces `console/production/1`.

## [1.104.0] — 2026-10-11

### Added
- Core 3.18.0. Announces `clone/from-backup`.

### Removed
- The warning for `[updates]` in `agent.toml`: schedules have been set from the panel since
  1.97.0.

## [1.103.1] — 2026-10-11

### Fixed
- Core 3.16.1: the test connects as the platform's superuser.

## [1.103.0] — 2026-10-10

### Added
- Core 3.16.0. Announces `backup/origin`.

## [1.102.1] — 2026-10-10

### Fixed
- Core 3.15.1: the backup fingerprint migration starts on a database that has backups.

## [1.102.0] — 2026-10-10

### Added
- **Hourly backup round** (`daemon/backup_round.py`) for all active environments, production
  and development: it retries the uploads of the last day, applies retention and frees disk
  space if needed. A step that fails does not stop the others.
- Announces `backup/verify`: the orchestrator can ask it for a test restore.
- Core 3.15.0.

## [1.101.1] — 2026-10-10

### Changed
- **`dooservice publish` checks the pull request before pushing** (core 3.14.2): title
  `[TAG] module: summary` and the `Summary`, `Reason`, `Changes`, `How to test`,
  `Deployment`, `Risks` and `References` sections in the publisher's language; if they are not
  met, it does not publish and says what is missing. Every pull request ends with
  "🤖 Generated with Dooservice". The co-author is added by the console image from 10 Oct
  2026.
- Core 3.14.2.

## [1.101.0] — 2026-10-10

### Fixed
- **PostgreSQL updates within its major version** (core 3.14.1). With dated tags
  (`16-20261009-3`), the agent believed the new image was of another major version and
  refused to change it: "that needs a guided migration", without touching the container. As
  the step stayed failed for that platform, it did not migrate the environments either. This
  version signs a new platform, which tries again.
- Core 3.14.1.

## [1.100.0] — 2026-10-10

### Changed
- **The platform round also runs when the maintenance window opens.** It used to run every
  hour from when the agent started, and a window that opened between two rounds waited up to
  an hour: the panel said 19:01 and the change arrived at 19:4x. Now it waits for whichever
  comes first, the hour or the window's opening plus 30 s, read in the server's time zone
  (`daemon/next_round.py`).

## [1.99.0] — 2026-10-09

### Changed
- **"Update now" also brings the platform.** The agent records the published platform in
  `update/requested-platform` (core 3.13.0) and its round takes it immediately, even if its
  ring has not been reached: it downloads and adopts the images right away. PostgreSQL, PgDog
  and Traefik wait for the maintenance window, which for that platform applies even if
  automatic updates are off; environments wait for their next deployment. Only that
  platform: the next one goes back to going through rings. Capability `platform-now/1`.
- The heartbeat's platform state is built in `daemon/heartbeat_platform.py`.
- Core 3.13.0.

## [1.98.0] — 2026-10-09

### Fixed
- **At start, the agent rewrites the `odoo.conf` of every environment that has changed**
  (core 3.12.0, without `dbfilter`) and immediately restarts the development ones. With the
  filter, Odoo listed the databases on every request without a session, exhausted the three
  connections to `postgres` that PgDog gives, and an environment without workers froze for
  15 s each time. Production ones pick up the new file on their next deployment or image
  renewal.
- Core 3.12.0.

## [1.97.0] — 2026-10-09

### Changed
- **Update schedules are set from the panel, not in `agent.toml`.** The agent stores the ones
  the orchestrator sends it in `update/schedule.json`, and both it and the updater use them:
  time zone, automatic updates, maintenance window and agent window. Until it receives them it
  uses the defaults: system zone, automatic, maintenance from 02:00 to 05:00 and no agent
  window. `[updates]` in `agent.toml` is no longer read and, if it is still there, a warning
  is logged; the template no longer carries it.
- **The agent updates itself at any time it has no jobs**, unless it has a window of its own:
  restarting it does not cut any container. What does cut service (PostgreSQL, PgDog, Traefik
  and recreating environments) still waits for the maintenance window, now in the server's
  time zone and with its daylight saving time.
- The heartbeat carries the applied schedule and the system zone, and announces the
  `schedule/1` capability.
- **Release notes for the customer, signed in the manifest.** Each version of this CHANGELOG
  carries a `### Novedades` section with `- es:` and `- en:` lines (they live in
  RELEASE_NOTES.md now), and each build of the
  images has its own in `docker-images/CHANGELOG.md`. `make bump` does not tag a version
  without them and the `platform` workflow does not sign a build without them
  (`scripts/release_notes.py`). The manifest keeps the previous ones; the panel shows each
  server the ones that reach it.
- The minimum hours of each ring come from the core (`Ring.minimum_hours`), the same data the
  orchestrator uses to estimate when each stage arrives.
- Core 3.11.0.

## [1.96.0] — 2026-10-09

### Changed
- **The updater does not restart the agent in the middle of a job.** The agent writes what it
  is doing (jobs, scheduled backups, a platform round) to `update/busy.json` every time it
  changes and with every heartbeat. The updater, with everything already downloaded, waits up
  to 20 minutes for it to be free. If it is not, it defers: the update requested from the
  panel is retried as soon as that run ends, and the window's one on the timer's next turn. A
  report older than 3 minutes is taken as a stopped agent. The updater service's
  `TimeoutStartSec` goes to 2400 s. It applies from the update after this one: the one that
  installs 1.96.0 is still done by the previous updater.
- **At start, the agent resolves the jobs a restart left cut off** (core 3.10.0): it undoes
  what a clone or a provisioning was creating and reports them as failed, instead of leaving
  them "in progress".
- The heartbeat carries the ids of the running jobs (`running_jobs`), which the orchestrator
  uses to close those an old agent left unreported.
- A provisioning or a clone that fails is undone entirely: the volume, the folder and the
  temporary copy too.
- Core 3.10.0.

## [1.95.0] — 2026-10-09

Requires core 3.9.0.

### Added
- **The console opens the AI in code or functional mode**, according to what was chosen in
  the panel. In functional mode the repository is mounted read-only and the AI only
  configures.

## [1.94.1] — 2026-10-10

### Fixed
- **The heartbeat did not carry the adopted platform or the revisions.** When the agent and
  gitd were added to it, the round's state was copied field by field and the new ones were
  left out, so the panel could not show `Odoo 18.0 · rev. …` on each environment. Now it
  starts from the complete state and changes only what the agent adds.

## [1.94.0] — 2026-10-10

Requires core 3.8.0.

### Added
- **`dooservice-agent images`** lists the platform's images on the server and their state
  (pinned, previous, in use or surplus) and **`images clean`** deletes the surplus without
  touching the rest. Use it instead of `docker prune`, which deletes what the agent has just
  downloaded.
- **`make rollback PLATFORM=…`** goes back to the images of a previous platform, in the ring
  the current one had reached. Every published platform is stored signed in
  `agent/platforms/<platform>.json` for this. The agent does not go back: fixes go forward.
- The summary of each run that signs a platform says what it brings, image by image.
- `docs/imagenes.md`: revisions, building, pinning, the lifecycle on the server, going back
  and what not to do.

### Changed
- **An agent release no longer changes images**: it carries those of the published platform.
  Only `make platform` pins new images, so an agent fix never brings a new Odoo.
- Signing understands `docker-images` date revisions (`18.0-20261010`, `18.0-20261010-2`) in
  addition to date-and-time ones.

## [1.93.0] — 2026-10-09

Requires core 3.7.0 and brings gitd 0.4.0.

### Changed
- `repo.branches` returns the commit of each branch, so a repository GitHub does not show to
  the app (an Odoo Enterprise fork) can be declared as a submodule.

## [1.92.0] — 2026-10-09

Requires core 3.6.0.

### Added
- `repo.branches`: lists a repository's branches from the server with the deploy key a
  checkout would use, for repositories GitHub does not show to the app (an Odoo Enterprise
  fork).

## [1.91.0] — 2026-10-09

Requires core 3.5.0 and brings gitd 0.3.0.

### Added
- Free up space from the panel: removes the repository copies that no environment on the
  server uses and that have gone unused for 15 or 30 days. Those an environment uses are not
  touched.

## [1.90.0] — 2026-10-09

Requires core 3.4.0.

### Fixed
- The platform's images are pulled by their dated name and their digest is checked, so on the
  server they appear only once and not also as `repository@sha256:…`. Those an earlier version
  already pulled by digest still appear duplicated until they are deleted.

### Removed
- `extra-addons`: environments no longer create or mount it, and Odoo loads only the
  project's repository with its submodules. Whatever was in that directory stays on disk and
  stops being loaded when the environment's `odoo.conf` is rewritten.

## [1.89.1] — 2026-10-09

Requires core 3.3.1.

### Changed
- When signing a platform, each of our images carries the name servers will see it under: the
  dated tag of its build with the same digest (`18.0-20261015-1210`), or its version and the
  platform's date if it has none. An image that does not change keeps its name in later
  platforms.
- `docs/actualizaciones.md` explains how images are named and cleaned on a server.

## [1.89.0] — 2026-10-09

Each repository is read with the credential the platform decides, and all the server's git
goes through gitd. Requires core 3.3.0 and brings gitd 0.2.0.

### Changed
- gitd 0.2.0: reads each repository with the credential it is sent, without trying others.
- The connected account's token is used only for private repositories where collaboration
  happens; public and own ones are read with their key.
- `dooservice-agent git check` asks gitd with the project's keys.

### Removed
- Local git without gitd and repositories added alongside the code.

## [1.88.0] — 2026-10-09

The whole server updates with a version, by rings and with rollback per component. Requires
core 3.2.0.

### Added
- **Step-by-step updater**: checks there is space, downloads the agent and gitd before
  touching anything, installs the agent, waits for it to report healthy, installs gitd and
  checks that it responds on its socket; if not, it goes back to the previous gitd. It keeps
  its state in `/var/lib/dooservice-updater/state.json`.
- **Platform**: every hour the agent reads the signed manifest and brings the images and the
  shared containers to what it pins, without cutting anything outside the window unless the
  platform is urgent. The heartbeat says where it is.
- **Rings**: `internal` and `canary` by name (`AGENT_INTERNAL`, `AGENT_CANARY`), `early` for
  the servers whose owner asked for it, `all` for the rest. `make platform` signs a new
  platform with the images in `platform.toml`; `make promote RING=…` and `make halt` move or
  stop it; the hourly `rollout` workflow takes it to the next ring when its time has passed
  and the orchestrator says the servers reached are fine, and stops it if not.
- **Update test in CI**: before publishing anything, the agent that servers run today is
  installed on the runner and updated to the new version with its own updater; it fails if a
  unit is missing, if gitd does not respond or if the agent does not report.
- Agent database migrations at start (core 3.2.0).

### Changed
- `make promote` no longer carries `VERSION` or `PERCENT` by default: it moves the published
  platform to a ring (`RING=`), with `PERCENT` only for `all`.

## [1.87.2] — 2026-10-09

### Fixed
- **A good update ended with a zlib error.** The updater wrote its last message with the
  `rich` console, which loads a new module; by then the process had already replaced its own
  executable, and PyInstaller reads missing modules from that file, which is now the new one.
  The installation was done; only the message failed. Now it goes out through `logging`,
  already loaded. It shows from the update this version performs.

## [1.87.1] — 2026-10-09

### Fixed
- **gitd was left installed without its service** on a server whose agent reached 1.87.0
  without going through `agent install` (with `update.sh`, for example): the binary was
  there, the systemd unit was not, and the updater said gitd was installed. Now it writes
  the units before enabling it, and if `agent install` or `systemctl` fail, the log says what
  they answered instead of taking it for granted.

## [1.87.0] — 2026-10-09

### Added
- **gitd travels with the agent.** The release publishes the version in `GITD_VERSION` next
  to the agent and signs it in the same manifest; the updater installs it when its hash
  changes and restarts `dooservice-gitd`. `agent install` writes its unit and
  `/etc/dooservice/gitd.toml` from the agent's data directory. If gitd is not installed or
  does not respond, the agent keeps doing git on its own.
- The environments' git goes through gitd when it responds (core 3.1.0): one pool per
  repository, environments that take up only their code, forks and Enterprise read with the
  token without keys, and earlier clones adopted the first time they are touched.
- **Publishing from the console** (`dooservice publish`) and from the panel: new branches and
  pull requests in the project and in the submodules that changed.
- The console's AI conversations are stored per person and environment, and can be resumed.
- The heartbeat reports whether gitd is installed, which version responds and how much its
  pools take up.
- The installer launches the updater when it finishes, so gitd arrives without waiting an
  hour.

### Changed
- Core 3.1.0.

## [1.86.0] — 2026-10-08

### Changed
- **The binary goes from 45.7 MB to 29.9 MB.** It included `boto3`, `botocore` and
  `structlog` without using them: backups are uploaded through URLs the orchestrator signs,
  so the server never needs a storage client.
- **Submodule keys are looked up only by the repository they open.** Those generated before
  core 2.5.0 were stored with the hash of the address and are no longer found: a server that
  has them must rename them before receiving this version (already done on
  dooservice-agent-1).

### Fixed
- Cloning accepts only addresses that name a repository: `ext::` and `file://` are rejected
  before reaching git.
- Starting, stopping or restoring an environment that has no container says so, instead of
  failing in Docker with a meaningless error.
- Creating or cloning an environment with a repository but without the repository's name says
  so, instead of trying to clone `git@github.com:None.git`.

## [1.85.1] — 2026-10-05

### Fixed
- `update.sh` on an agent older than 1.85.0 tried to delegate to an updater that agent does
  not have ("Unknown command update"): the CLI answers `--help` fine even if the command does
  not exist. Now it decides by the version number.

## [1.85.0] — 2026-10-05

### Added
- **The agent updates itself.** A systemd timer (`dooservice-agent-update.timer`) checks the
  signed release manifest every hour and installs the new version within the server's
  maintenance window (by default 2 to 5, local time; `[updates]` in `agent.toml`). An urgent
  version does not wait for the window and one below the minimum is installed even if
  `automatic = false`.
- **It installs only what the platform signs.** The manifest is signed with ed25519 and the
  binary is checked against the hash it carries; whoever controls the download server cannot
  slip in another binary.
- **Automatic rollback.** After restarting, the updater waits for the agent to report it is
  healthy on the new version; if it does not within 3 minutes, it puts the previous binary
  back and does not retry that version on its own.
- **"Update now" from the panel** (`agent.update`): the agent leaves a request that a systemd
  `.path` turns into a run of the updater as root.
- Phased deployment: canary servers receive the version when it is tagged and
  `make promote VERSION=… PERCENT=…` takes it to the rest; `URGENT=true` and `MIN=…` for a
  security update.
- The heartbeat reports the agent's version and the version it had to roll back from.
- `update.sh` delegates to the agent's updater when it already has one.
- The release runs the tests before building.

## [1.84.0] — 2026-10-05

### Security
- **No name can take a deletion out of its folder** (core 2.8.0): deleting a project or an
  environment is refused if the path does not end up inside the projects folder, and new
  projects accept only names in lowercase letters, digits and hyphens.

## [1.83.0] — 2026-10-05

### Fixed
- **Restoring and rolling back no longer destroy production** (core 2.7.0): the backup is
  validated before stopping anything, a full backup of the environment is made before
  loading, and a database-only backup keeps the attachments. Rollback is refused if the
  backup of its revision is missing, and rebuilding production makes a backup first.

### Security
- **Credential renewal proves it holds the seed**: it signs the instant with the key that
  never leaves the server, in addition to sending the JWT.
- **Results carry the agent's id** in the subject (core 2.7.0).
- **The installer and `update.sh` check the binary's hash** before running it; the release
  publishes `dooservice-agent.sha256` next to the binary.
- **The server name is normalized**: lowercase, letters, digits and hyphens, like a DNS
  label. A hostname with dots left the server not showing as online.

## [1.82.1] — 2026-10-04

### Changed
- **The purge leaves two backups per environment** (core 2.6.1): the latest and the latest
  pre-deployment one. It used to keep all the pre-deployment backups that a deployment
  pointed to.

## [1.82.0] — 2026-10-04

### Fixed
- **Large backups upload** (core 2.6.0). The upload was thrown away entirely as soon as a
  single one of its 50 MB parts failed, so backups of several gigabytes almost never reached
  the bucket and stayed on the server's disk as their only copy. Each part is now retried up
  to four times, and an upload that is abandoned is aborted instead of leaving its parts
  taking up space in the bucket.

### Added
- **One-off backup purge.** The retention job accepts `latest_only` (leave each environment
  with its most recent backup, keeping those a deployment points to) and `forget_history`
  (delete the records of backups that no longer have a file). The agent announces it in the
  heartbeat as `retention/purge`.

## [1.81.3] — 2026-10-02

### Fixed
- **"Waiting for key" on submodules whose key was already authorized** (core 2.5.3). The
  probe looked for the repository's key only under the new name, and those of running
  servers are written with the old one: it did not find them, tried only the project's key
  (which on GitHub opens only the main repository, because a deploy key belongs to one
  repository) and answered that a credential is needed.
- `dooservice-agent repo probe` called a method that no longer exists.

### Changed
- Keys are generated and installed as `dooservice-<project>-deploy`, both the project's and
  each repository's. Those issued before that change have `dooservice-submodule` written
  inside; it is only the label and they keep working, so nothing has to be regenerated or
  reauthorized on GitHub.

## [1.81.2] — 2026-10-02

### Fixed
- **Checking access to a repository failed for all of them** (core 2.5.2). Every probe
  answered `'function' object has no attribute 'probe'`, so the addons screen left every
  repository as "unchecked" (including those already checked and working) and pressing
  "Check keys" again fixed nothing because the fault was in the agent. I broke it in 1.81.0.
  The same in `dooservice-agent repo probe`.

## [1.81.1] — 2026-10-02

### Fixed
- **`git.pull` crashed before doing anything** (core 2.5.1). `AttributeError` on
  `pending_submodules`, with the submodule already synchronized and the backup already made,
  so the deployment never happened. I broke it in 1.81.0 by renaming that field. **Every
  server on 1.81.0 must update to this one.**

## [1.81.0] — 2026-09-27

### Fixed
- **Submodules are fetched with git again** (core 2.5.0). `--depth 1` on a submodule means
  the commit the superproject pins, and libgit2 read it as the tip of a branch: a pinned
  commit that was not the tip came back as `object not found`. It had been like this since
  1.74.0.
- **The deploy key is found however the customer writes the address.** It was stored under
  the hash of the URL text, so a key generated for the SSH form was invisible to a checkout
  that read the HTTPS form in `.gitmodules`: the submodule showed "waiting for key" with the
  key already pasted into GitHub. Keys already written are still read: there is nothing to
  migrate on servers.

### Upgrading
- **`git` installed on the server**, as before 1.74.0. It is what brings submodules in
  properly, and it is run with hooks, fsmonitor and the `file://` and `ext::` transports
  turned off from the command line.
## [1.80.0] — 2026-09-26

### Removed
- **Configuration sessions** (core 2.4.0). The agent no longer handles `session.read`,
  `session.plan` or `session.propose`: the feature is removed entirely.

## [1.79.1] — 2026-09-26

### Fixed
- **Configuration sessions never managed to open the bridge** (core 2.3.1). Reading the
  environment and preparing the plan both failed with "type object 'EnvironmentRepository'
  has no attribute 'get_by_id'". Updating the agent to this version is what fixes it on
  the server.

## [1.79.0] — 2026-09-26

### Changed
- **The model key is no longer set in `agent.toml`** (core 2.3.0). The `[sdk.ai]` block is
  gone: each organization configures the account from the platform and it travels with the
  job. If you had it set on a server, remove it: it is no longer read.

## [1.78.0] — 2026-09-26

### Added
- **The agent handles configuration sessions** (core 2.2.0): it reads the environment,
  proposes the plan and turns a request into actions. None of this writes to Odoo.
- The provider key must be set in the server's `agent.toml`:

      [sdk.ai]
      api_key = "…"
      model   = "claude-sonnet-5"

  Without it the server replies that it cannot, instead of opening a session that does not
  think.

## [1.77.0] — 2026-09-26

### Removed
- **The agent stops running AI cases** (core 2.0.0). With them go the pass jobs,
  configuration snapshots and test scripts. What they left on disk is still deleted at
  startup, as since 1.72.0.

The bridge over `odoo shell` is kept: it is what the upcoming configuration session will
use.

## [1.76.0] — 2026-09-23

### Fixed
- **Websocket bus and cron connections are no longer recycled every hour** (core 1.62.0),
  the pools of an entire server fit within its PostgreSQL, and the proxy stops cutting
  websockets after five minutes. An environment created or rebuilt from this version on
  also writes its `max_cron_threads`, its websocket timeouts and the `db_maxconn` that
  corresponds to it.

## [1.75.0] — 2026-09-22

### Fixed
- **What 1.73.0 and 1.74.0 claimed to ship is now actually inside the binary.** Both were
  tagged with uncommitted code, so they were published with the new number and the 1.72.0
  program: no mount sweep at startup, no `env remount`. `make bump` now refuses to tag if
  anything is uncommitted, which is the only thing that distinguished a real release from
  an empty one.

## [1.74.0] — 2026-09-22

### Added
- **`dooservice-agent env remount`**: the same mount sweep the agent runs at startup,
  launched by hand and with a table of what was done for each environment. The startup one
  happens where nobody is looking; this one answers.

### Fixed
- **The startup sweep now always leaves a trace** (core 1.61.0), and finds the container
  by its name when the stored identifier no longer exists.

## [1.73.0] — 2026-09-22

### Fixed
- **At startup, the agent recreates containers that do not mount the addons** (core
  1.60.0). Environments created before the addons were split across `/mnt/addons` and
  `/mnt/extra-addons` loaded neither of them no matter how much the code was on the
  server: a container keeps the mounts it was born with. Its `odoo.conf` is rewritten,
  `addons_path` is repointed and the container is created again. No directory is deleted,
  the data lives in a named volume that survives, and a stopped environment stays
  stopped. It runs in the background, so the server answers the orchestrator in the
  meantime.

## [1.72.0] — 2026-09-21

### Fixed
- **When cloning or fetching the code fails, the error says which repository and which key
  were tried** (core 1.59.0). Before, only what the other end replies arrived, which
  mentions neither.

## [1.71.0] — 2026-09-21

### Fixed
- **Cloning or rebuilding an environment without the project key says what is missing**,
  instead of the `remote rejected authentication: Failed getting response` that the other
  end replies when offered a key that is not on disk (core 1.58.1).

## [1.70.0] — 2026-09-21

### Fixed
- **The pre-backup dump no longer dies waiting for a connection.** An Odoo asked for more
  connections than the pooler hands out and kept the entire pool; it now adjusts to what is
  available and leaves room to dump, restore and create databases (core 1.57.0).

### Added
- **Fetching a single repository**: the one just added, or the one requested by the button
  on its row, without checking the others.

## [1.69.0] — 2026-09-21

### Fixed
- **Backups and restores no longer run out of connections.** They talked to PostgreSQL
  through the back door while the environment goes through the pooler, and on a server
  with a tight `max_connections` that ends in "remaining connection slots are reserved for
  roles with the SUPERUSER attribute" (core 1.56.0).

## [1.68.0] — 2026-09-21

### Removed
- **The modules each repository brings are no longer counted or reported** (core 1.55.0).
  What Odoo needs —the folders in `addons_path`— does not change.

## [1.67.0] — 2026-09-20

### Changed
- **A submodule is fetched over SSH with its key and an added addon over HTTPS with the
  account**, with no mix-ups: no credential is offered anymore over a transport that does
  not understand it (core 1.54.0).

## [1.66.0] — 2026-09-20

### Fixed
- **Checking access to a private repository stopped working for the whole environment.**
  Asking about the HTTPS address with SSH keys raised `invalid credential type` and the
  job died before trying the `git@…` address that does open: thirteen submodules showed as
  "waiting for key" while they were being cloned every day (core 1.53.0).

## [1.65.0] — 2026-09-20

### Added
- **The log says which keys were used to query each repository** and what the server
  replied, so it can be inspected with `journalctl -u dooservice-agent` (core 1.52.0).

## [1.64.0] — 2026-09-20

### Added
- **`dooservice-agent git check <url> --project <project>`**: queries a repository from the
  server itself and says which key was tried, what it replied and which branches it has. It
  also prints whether the libgit2 in this binary includes SSH support, which is the only
  thing that would explain `git` cloning a repository while the agent cannot even look at
  it.

## [1.63.0] — 2026-09-20

### Fixed
- **Checking access to a submodule tries the same keys as cloning it**: its own and the
  project's, in that order. Repositories authorized with the project key stop showing as
  "waiting for key" while they clone without problems (core 1.51.0).

## [1.62.0] — 2026-09-20

### Changed
- **Submodule keys are named `dooservice-<project>`**, like the main repository's, so they
  can be recognized in GitHub's list of deploy keys (core 1.50.0).

## [1.61.3] — 2026-09-20

### Fixed
- **Syncing an added repository no longer fails with `'str' object has no attribute
  'exists'`**, and two repositories with the same name no longer share a folder
  (core 1.49.3).

## [1.61.2] — 2026-09-20

### Fixed
- **Syncing submodules and opening an operator console failed** by calling methods that
  the rewrite of the git service had taken away (core 1.49.1).

## [1.61.1] — 2026-09-20

### Added
- **When checking a repository, this server also says which branches it has** and which one
  it calls its own, read from the same connection it already opened to find out whether it
  could read it (core 1.49.0). This way the branch is chosen from a list instead of being
  typed from memory.

## [1.61.0] — 2026-09-20

### Added
- **This server publishes its sealing key in every heartbeat**, and with it the
  orchestrator sends it credentials that only it can open: neither the broker nor a copy of
  the orchestrator's database can read them. The private half is generated here the first
  time and never leaves this disk (core 1.48.0).
- **An environment's addons are mounted on two paths**: `/mnt/addons` for the project's
  repository and `/mnt/extra-addons` for what the platform adds, one folder per repository.
  An environment that already exists keeps working as it is; it takes both paths when its
  container is created again.

### Changed
- Cloning and fetching code go through libgit2 instead of the command line, so a credential
  is no longer a string visible in the machine's process list.

## [1.60.0] — 2026-09-20

### Fixed
- **A comparison between two environments came out with five differences nobody made**: the
  database secret, its uuid, its creation date, the address it answers to and the
  neutralizer mark. They are each database's identity, not its configuration, and are no
  longer snapshotted (core 1.47.0).

## [1.59.0] — 2026-09-20

### Fixed
- **Snapshotting an environment failed with `payload.py: No such file or directory`.** The
  bridge mounted its program from the SDK's source tree, which does not exist when the agent
  is a binary: Docker created the empty directory and the container died from the inside.
  Now that program ships inside the binary, is written to `{data_dir}/bridge` the first time
  it is needed and is rewritten when the agent is updated (core 1.46.0).

### Added
- `dooservice-agent bridge check` — writes the bridge program and says where it ended up.
  It checks at a glance that this server can open a bridge, instead of finding out when
  someone asks for a snapshot.

## [1.58.0] — 2026-09-19

### Added
- **The functional mode jobs** (core 1.45.0). This server can now snapshot an environment's
  configuration, compare two snapshots, sweep what changed outside the catalog, rehearse a
  pass on a clone, take it to production with a prior backup and rollback, run a test script
  and handle a case's turn.
- **The case manager alongside the console manager.** One runner per case, with no shell and
  no database access: whatever it wants to know about the customer's Odoo it asks for
  through the bridge, and what leaves this server are references to records, never their
  rows.

### Changed
- It needs the image `ghcr.io/dooservice/dooservice-case-runner:1` for case turns and a
  script draft. The rest of the functional mode does not depend on it.

## [1.57.0] — 2026-09-18

### Fixed
- **A published project did not respond even though the tunnel was up** (core 1.44.0). The
  route to the relay through the tunnel interface was missing, so this server answered
  through its usual gateway and the response got lost in the customer's router. It is
  applied when the project is published again, with nothing to touch by hand.

## [1.56.1] — 2026-09-18

### Fixed
- **Updating did not rewrite the systemd unit.** The updater called a command that does not
  exist —it is `agent install`, not `systemd install`— and on top of that silenced the
  failure, so a server updated to 1.56.0 kept the previous unit: without `CAP_NET_ADMIN`,
  and therefore unable to open the tunnel to the relay. It now does it correctly and, if it
  fails, says so and explains what to run.

### Upgrading
- Anyone who already updated to 1.56.0 does not need to reinstall: it is enough to run
  `sudo dooservice-agent agent install && sudo systemctl restart dooservice-agent`.

## [1.56.0] — 2026-09-18

### Added
- **A private server can open an outbound tunnel to a relay** (core 1.43.0), which is what
  allows publishing one of its projects on the internet without opening a single port on
  the customer's router. The server generates its key, the private half never leaves the
  machine, and the tunnel only accepts traffic from the relay.
- The service now requests `CAP_NET_ADMIN` —a specific capability, not root— because
  creating a network interface requires it, and the installer adds `wireguard-tools`.
  Servers already installed receive both when updating with `update.sh`, which also
  rewrites the systemd unit.

## [1.55.0] — 2026-09-18

### Fixed
- **The Windows installer opens ports 80 and 443 in the Windows firewall.** It only adjusted
  the Hyper-V firewall, and with *mirrored* networking a request to the machine's address is
  filtered first by the Windows firewall, which blocks everything inbound without an
  explicit rule: inside Ubuntu everything responded and from any other machine on the
  network the connection never even got established. The rules are limited to the local
  network, which is where this server lives. If you already installed it, run the script
  again or create the rules by hand.
- **The machine itself also reaches its instances.** The `.wslconfig` that the installer
  writes adds `hostAddressLoopback=true`: without that key, a request from Windows to its
  own address does not reach Ubuntu, so every machine on the network opened the
  environments except the one acting as the server. It is no longer necessary to touch the
  `hosts` file.

## [1.54.0] — 2026-09-18

### Fixed
- **An environment with workers now responds on a private server** (core 1.42.0). Its long
  polling router named a certificate issuer that does not exist in private mode, and
  Traefik silently drops the whole router: the environment was left without a route and the
  HTTPS request died by timeout. Environments already created receive the fix when they are
  deployed again.

## [1.53.0] — 2026-09-18

### Fixed
- **A private server no longer tries to validate its domains over HTTP-01.** Enrollment now
  tells it where its certificates come from and `bootstrap configure` applies it, so a
  machine installed with `--private` starts up waiting for the certificate that the
  orchestrator issues by validating over DNS, instead of asking Let's Encrypt to reach a
  local network address. Requires orchestrator 17.8.0; against an earlier one, which does
  not send that data, it behaves as before.

## [1.52.0] — 2026-09-18

### Fixed
- **PgDog no longer shows as "unhealthy"** and **Postgres no longer kills the pool's
  connections** (core 1.41.0). The first was a health check that used a tool its image does
  not include; the second, an `idle_session_timeout` that closed pooled connections and
  returned the error to Odoo. Servers already installed receive the fix by recreating those
  two containers: `docker rm -f dooservice-pgdog dooservice-postgres-backend` and
  `dooservice-agent bootstrap start`. The data is in its volume and is not touched.

## [1.51.8] — 2026-09-18

### Added
- **The installer checks ports 80 and 443 before starting**, by connecting to them instead
  of looking at the socket table: in WSL with mirrored networking, whatever occupies the
  port lives on the Windows side —FortiClient's web filter, IIS, any local server— and does
  not appear in this machine's table. If something responds, it stops before touching
  anything and says what to look at. If what responds is this very server's proxy, it
  continues: reinstalling a machine that already works is no reason to refuse.

## [1.51.7] — 2026-09-18

### Fixed
- **The infrastructure error assumed a cause that was not the right one.** It said it is
  almost always the machine failing to reach the registry, and on Windows with WSL it is
  usually the ports: Traefik answers on 80 and 443 and cannot share them. The message now
  describes both, each with the command to check it.

### Added
- **The Windows installer checks 80 and 443 before starting** and, if they are occupied,
  says by what name —IIS, the web publishing service, whatever it is— instead of letting it
  fail eight steps later as a Docker error. With mirrored networking, Windows' ports are the
  server's ports.

## [1.51.6] — 2026-09-18

### Fixed
- **An installation that was cut off halfway left the agent unable to read its
  credentials.** The step that hands the data directory over to the service user ran after
  bringing up Postgres, PgDog and Traefik, so if something failed there —an image that
  could not be pulled, for example— the credentials that enrollment had just written were
  still owned by root, and the agent started and died in a loop with a `Permission
  denied` that did not say where it came from. They are now handed over before anything is
  brought up, and again at the end to pick up what those services write. The error message
  for that step also includes the `chown`, for anyone with a half-installed machine.

## [1.51.5] — 2026-09-18

### Changed
- **The installer no longer asks anything.** The region, the NATS address and this server's
  address were three questions with a known answer, and each was one more chance to answer
  wrong: the address came prefilled with the public one, so a laptop that accepted that
  value published its instances on its own router. Now the address is detected —the public
  one, or the one on its network when installed with `--private`—, the region comes from
  the machine's time zone and NATS is the platform's. All three can still be given with
  `--ip`, `--region` and `--nats`.

### Fixed
- **The Windows installer closed the window on failure.** It ended with `exit`, and since it
  runs inside the PowerShell session of whoever launches it, that closes their console
  —and with it the message explaining what had happened, which was the only thing they
  needed to read—. It now stops and leaves the window open.

## [1.51.4] — 2026-09-18

### Fixed
- **The Windows installer did not see the Ubuntu installations already present.** Two
  causes, both fixed: in a rewrite the line that requested the list was lost, so the list
  was empty and every option showed as "install a new one"; and `wsl.exe` answers its
  listings in UTF-16, which PowerShell reads as something else and returns names with a
  null character between each letter, which match nothing. It is now read with the correct
  encoding and the previous one is restored.
- A distribution that has never been opened does not answer which version it is; instead of
  ignoring it, it appears in the list as "version unknown". The installer inside refuses
  all the same if it turns out to be too old, so trying costs nothing.

## [1.51.3] — 2026-09-18

### Fixed
- **The Windows installer asks which Ubuntu to install on.** It used to look for exactly
  `Ubuntu-24.04`, so a machine with a plain `Ubuntu` ended up with a second distribution
  alongside it without anyone asking. It now checks which version each one has, discards
  those older than 24.04 —without touching them— and shows a list with the ones that work
  and the ones that could be newly installed, to choose from. Each distribution is a
  separate machine, with its own files and its own Docker, and which one hosts the server is
  not a decision to make for anyone. With a single option it does not ask, and
  `DOOSERVICE_DISTRO` selects one without asking.
- **It does not delete, rename or replace any distribution.** If a new one is needed, it is
  installed alongside and that is stated.
- **Ubuntu 22.04 is no longer advertised as supported**, on Linux and on Windows. It never
  was: the agent is a binary built on 24.04, so on a 22.04 it does not even start. The
  installer now says so and stops, instead of leaving a server that does not come up. From
  24.04 onward; above 26.04 it warns that it is untested.

## [1.51.1] — 2026-09-18

### Fixed
- **The Windows installer printed broken characters.** The script travels as plain text and
  the PowerShell console does not decode it as UTF-8, so the boxes and section marks
  appeared as pairs of symbols. Everything it prints is now ASCII.

## [1.51.0] — 2026-09-18

### Added
- **`--uninstall` in the installer.** It undoes what it set up, in the order that keeps the
  machine up while it happens: the service, then what that service brought up —Postgres,
  PgDog and Traefik— and finally the binary and its user. **The instances and their
  databases stay**, because a server is withdrawn from the platform far more often than
  someone wants to destroy what is inside. With `--purge` that is deleted too: containers,
  volumes and `/var/lib/dooservice`, with no way back. Docker is not touched, since it does
  not belong only to the agent.

## [1.50.1] — 2026-09-18

### Fixed
- **`install-wsl.ps1` is published with the rest.** The Windows script was included in 1.50.0
  but the step that uploads it to `get.dooservice.sh` was not, so the command the panel
  showed downloaded a file that was not there. This version changes nothing else: it exists
  so that it gets published.

## [1.50.0] — 2026-09-18

### Added
- **`--private` in the installer.** It takes the address the machine has on its own network
  instead of asking the internet —which returns the router shared by the whole office— and
  tells the orchestrator that this server is private, so it appears in the panel as what it
  is without anyone having to change it.
- **`install-wsl.ps1`, the Windows installer.** It checks that Windows is 11, installs WSL
  with Ubuntu if missing, sets WSL networking to mirrored mode —without that, whatever
  listens inside is invisible to the rest of the network, which is exactly where the
  instances need to be reached— opens the Hyper-V firewall and runs the usual installer
  inside with `--private`. It is the half of the work that Linux cannot do by itself.

### Changed
- The installer warns if the Ubuntu version is not one of the tested ones (22.04 or 24.04)
  and explains, when it is not Ubuntu, why it cannot continue.

## [1.49.0] — 2026-09-18

### Fixed
- **If the infrastructure does not start, the installer says why and where to continue.**
  Pulling the three images is the first thing the machine does against the internet, and
  the first thing to fail when its network is not what it seems. Before, it stopped with a
  Docker library error that also lied —"No such image", about an image that does exist
  (core 1.40.0)—. Now the message carries the real reason, the `docker pull` to check it,
  what to look at depending on the response, and the two commands to finish the
  installation without repeating it: the agent is already installed and the server is
  already claimed.

## [1.48.0] — 2026-09-18

### Removed
- **The screenshot service** (core 1.39.0): it ran on every server, answered on the
  machine's subdomain and held a certificate for it, and nobody ever asked it for a
  screenshot. On update, the agent removes it from the machine; the orchestrator removes the
  DNS record that pointed at it. `dooservice bootstrap status` no longer lists it.

## [1.47.0] — 2026-09-17

### Changed
- **The installer no longer asks when there is nobody to ask.** A newly created machine runs
  `install.sh` from cloud-init, before anyone logs in over SSH: there is no terminal there,
  and every unanswered question aborted the installation with `/dev/tty: No such device or
  address`. Now, without a terminal, the default value is used —the IP is detected by the
  installer itself, as always— and a question that has no default becomes a clear error
  saying which option is missing. With a terminal nothing changes.

### Removed
- `ask_secret` and `confirm`, which nobody called.

## [1.46.1] — 2026-09-17

### Fixed
- **Odoo 20 environments responded 502** (core 1.38.1): Odoo 20 listens by default only
  inside its container, so the proxy could not reach it. Existing environments receive the
  fix when rebuilt; new ones, from the moment they are born.
- The container healthcheck no longer queries `localhost`, which reported `healthy` even
  when the environment was unreachable.

## [1.46.0] — 2026-09-17

### Fixed
- **The environments' database filter** (core 1.38.0): `odoo.conf` wrote it under a name that
  Odoo does not recognize. Environments that already exist receive the fix when rebuilt; new
  ones, from the first start.

### Added
- **Odoo 20.** Nothing needed to change here: the version was already a free-form string. The
  server downloads `dooservice-odoo:20.0` and `dooservice-operator:20.0` when creating the
  first environment of that version.

## [1.45.0] — 2026-09-16

### Removed
- **The AI implementer agent** (core 1.37.0). The agent stops handling cases and changesets
  and no longer subscribes to their NATS topics. The console with Claude Code and opencode
  does not change.

### Changed
- **At startup it deletes what the cases left behind** on the server: their conversations and
  the table that returned real personal data to the placeholders. Nothing uses them anymore.

## [1.44.1] — 2026-09-16

### Fixed
- **Rehearsing and applying work from the binary.** The script that runs the steps inside
  Odoo is not imported, it is read from disk, and PyInstaller only packages what is
  imported: the binary did not include it and every rehearsal failed with `No such file or
  directory`. It now goes in the spec as data. Includes core 1.36.1.

## [1.44.0] — 2026-09-16

### Added
- **Rehearses and applies changesets** (core 1.36.0). It handles `ai.changeset.rehearse` and
  `ai.changeset.apply`: it runs a plan's steps with Odoo's ORM in a single-use container next
  to the environment, never rehearses in production and, when applying, makes a backup,
  checks that production has not changed since the rehearsal and restores the backup if a
  step fails.

## [1.43.1] — 2026-09-16

### Fixed
- **`--name` in the installer now decides the server's name.** Enrollment happens before the
  configuration is written, so the name never reached it and the server was claimed with the
  `hostname`: it was registered under one name and running under another, with NATS
  credentials that rejected all its subscriptions and the service restarting in a loop. The
  installer now passes the name to enrollment, and `dooservice-agent enroll` accepts `--name`
  to claim a server by hand with the correct name.

## [1.43.0] — 2026-09-16

### Added
- **Certificate on servers with no open ports** (core 1.35.0): the agent generates its
  private key, which never leaves the machine, hands a CSR to the orchestrator and serves
  the certificate it returns. Traefik picks it up from a watched directory, so renewal cuts
  no connection. It needs `openssl`, which Ubuntu already includes.

## [1.42.0] — 2026-09-15

### Added
- **Implementation cases and company profile** (core 1.34.0): the agent passes each turn the
  case's agent (`implementer`) and the company profile, publishes the configuration plan the
  runner proposes and handles `ai.profile.discover`, which starts the runner in profile mode
  with the environment's read-only role. It needs the image
  `ghcr.io/dooservice/dooservice-case-runner:1` at version 1.1.0: on a server that already had
  the previous one it must be updated with `docker pull`.

## [1.41.0] — 2026-09-15

### Added
- **Read-only AI cases** (core 1.33.0): the agent answers business questions about
  production and development with a hardened runner per question, with Anthropic or OpenAI
  depending on the case. It advertises `ai-case/1` only if its NATS connection has the case
  subjects, and at startup it cleans up the runners left by a previous run. The image
  `ghcr.io/dooservice/dooservice-case-runner:1` is required on the server; if it is not
  there, it is downloaded the first time.

## [1.40.0] — 2026-09-15

### Added
- **The console AI answers in the user's language** (core 1.32.0): the agent passes the
  operator container the language the console was opened with.

## [1.39.0] — 2026-09-15

### Changed
- **Claude Code and opencode also open in environments without a repository** (core 1.31.0),
  in configuration mode. The operator of those environments mounts the addons empty and
  read-only, so code the environment does not have cannot be installed.

## [1.38.0] — 2026-09-15

### Changed
- **Odoo memory limit in exact megabytes** (core 1.30.0), not rounded to whole gigabytes: it
  is the same as what the orchestrator reserves, and on a small server it leaves room for a
  development environment next to a production one. It applies to containers created or
  rebuilt from this version on.

### Fixed
- **A clone no longer copies the workers of the source environment** (core 1.30.0): it uses
  the ones the orchestrator sends.

## [1.37.0] — 2026-09-11

### Removed
- **The `odoo` console** (core 1.29.0). The agent no longer opens shells inside the container
  that serves an environment; every console runs in its operator container.

### Fixed
- **opencode did not start in the console** (core 1.29.0): the operator's `/tmp` is now
  mounted with `exec`, where opencode unpacks and loads its native library.

## [1.36.0] — 2026-09-11

### Added
- **Operator consoles: terminal, Claude Code and opencode** (core 1.28.0). The daemon passes
  the console manager the directory of its sockets and the operator image downloader, which
  in the background fetches the image for each Odoo version with development environments
  on the server and refreshes it every six hours.

- **The heartbeat advertises `operator/{version}`** for each operator image present, in
  addition to `console/1`: a console in operator is not offered until its image is there.

- **At startup it cleans up what a previous run left behind**: it removes any operators and
  their networks that are still alive and recovers and sanitizes their working copies before
  handling anything.

## [1.35.0] — 2026-09-11

### Added
- **The agent provides terminal consoles** (core 1.27.0). The daemon builds the console
  manager as soon as it connects to NATS, passes it to the dispatcher so that `console.open`
  and `console.close` reach it, and closes live sessions on shutdown, with a reason, so that
  no orchestrator audit row is left open.

- **The heartbeat advertises `console/1`**, but only if the JWT it connected with allows it
  the console subjects. Old credentials do not carry them, and the connection keeps the JWT
  it authenticated with until it reconnects: after receiving new credentials from the
  orchestrator the agent must be restarted for the console to appear.

### Fixed
- **A slow query left the server unable to answer the others** (core 1.27.0). Each
  synchronous query is now handled in its own task.

## [1.34.3] — 2026-08-26

### Fixed
- **Cloning an environment still did not neutralize its own modules** (core 1.26.2). The 1.34.2
  fix mounted the addons directory, but in a clone that directory does not yet exist when the
  data is imported: the repository is cloned thirty steps later.

  A clone now neutralizes twice: on import, which immediately disables the cron jobs and
  email of the base modules, and again after cloning the repository, which applies the
  `neutralize.sql` of each own module and each OCA module.

## [1.34.2] — 2026-08-26

### Fixed
- **Neutralizing left every non-Odoo module intact** (core 1.26.1). An environment cloned from
  production claimed to be neutralized, and its own and OCA modules kept production's
  credentials, cron jobs and mail servers.

  The ephemeral container that neutralizes mounted `odoo.conf`, which names
  `/mnt/extra-addons`, but did not mount that volume. Odoo discards with a warning —not with
  an error— any `addons_path` entry that does not exist on disk, so it neutralized only the
  base modules without failing at any point.

  It affects both paths: the standalone neutralize and the clone's. Environments cloned
  before this version are still not neutralized and must be neutralized again.

## [1.34.1] — 2026-08-26

### Changed
- **New backups are stored under the organization the server belongs to** (core 1.26.0). This
  side sends the project and the origin; the path is composed by the orchestrator, which is
  the one that knows whose this server is. What was already uploaded is not moved and is
  still downloaded the same way.

- The file name becomes `20260826T143000Z-scheduled-full.zip`: sortable, and with the origin
  visible without having to cross-reference the database.

## [1.34.0] — 2026-08-26

### Changed
- **An environment keeps a history, not a single backup.** The scheduler removed all earlier
  scheduled ones as soon as there was a new one, so someone who discovered on Monday that
  something broke on Friday only had last night's — with the problem already inside.

  Now 7 daily, 4 weekly and 3 monthly are kept, plus the last 3 pre-deploy and the last 5
  manual ones (core 1.25.0). It is applied after each scheduled backup, and the orchestrator
  can request it on demand with `backup-storage --prune`.

  A backup that a deployment still needs to roll back is not removed even if its age says
  otherwise: that is what keeps a revision reversible.

## [1.33.1] — 2026-08-26

### Fixed
- **A server could end up keeping backups on its own disk without saying why.** If it was
  missing `orchestrator_url`, or could not find its NATS identity, it did not ask for
  destinations and logged nothing. A backup that stays on the server because the plan says
  so and one that stays because of a configuration failure looked identical, and the
  difference only showed up when trying to download it. It now says so in the log, with the
  specific reason (core 1.24.1).

- **`orchestrator_url` is read from a single place.** It goes at the root level of
  `agent.toml`, the same one used to enroll and renew credentials. The SDK stopped also
  reading it from the `[sdk]` table, where TOML assigned it if the line fell below the
  section header — and where the agent then overwrote it with the empty value from the
  root (core 1.24.2).

### Upgrading
Check that the key is **before** `[sdk]`. This command tells you:

    awk '/^\[/{s=$0} /orchestrator_url/{print NR": "(s==""?"ROOT (correct)":"inside "s" (move up)")}' /var/lib/dooservice/agent.toml

And to see where a backup goes, or why it goes nowhere:

    sudo journalctl -u dooservice-agent --since "10 min ago" | grep -i backup

## [1.33.0] — 2026-08-26

### Changed
- **This server no longer stores storage credentials.** `[sdk.s3]` disappears from
  `agent.toml` and the installer stops asking about S3. It was the last plaintext key on a
  machine that its customer administers.

  Backups are still uploaded from here, because that is where the files are: what changes is
  that the agent asks the orchestrator where to put them and uploads with the signed URLs it
  receives. With no orchestrator to ask, or with an organization whose plan keeps backups on
  its server, the file stays on this disk — which is where they all lived before there was
  anywhere else.

### Fixed
- **An automatic backup that failed left the environment with none.** The scheduler deleted
  the previous scheduled backups *before* creating the new one, so a failure took away the
  copy that was left, exactly when it was needed most. It now creates first and removes
  afterwards.

### Upgrading
Delete `[sdk.s3]` from `agent.toml` — it is ignored, but it is where the key is. Check that
none remains:

    sudo grep -n "secret_key\|access_key" /var/lib/dooservice/agent.toml

## [1.32.1] — 2026-08-26

### Fixed
- **Capture's subdomain is now the agent id, so the record published for it matches.**
  The orchestrator publishes this server's own name from the id it knows the server by;
  capture derived its hostname separately, from `capture_hostname` or the OS hostname.
  They agree on every real install — both fall back to the same hostname — but nothing
  made them, and where they diverged the service answered on a name nobody had
  published. It is now set from the agent id at startup.

## [1.32.0] — 2026-08-26

### Changed
- **This server no longer holds DNS credentials, or decides its own domain.** Both
  moved to the orchestrator. `[sdk.dns]` is gone from `agent.toml` entirely, and
  `[sdk.proxy]` with it; the installer stops asking for a base domain, an ACME email
  or a provider token. What that removes is a Cloudflare token in plaintext in the
  config file, in the agent's own database, and in the Traefik container's
  environment — on a machine its customer administers.

  The orchestrator hands the domain over when the server is claimed, and the agent
  keeps it in `{data_dir}/proxy.json` so `bootstrap configure` has something to read.
  Afterwards it arrives over NATS as `proxy.configure`. Certificates come from HTTP-01,
  which needs the record to exist and nothing else — and the orchestrator creates it
  before this server is ever asked to serve the name.

  `bootstrap configure` loses `--base-domain`, `--acme-email`, `--dns-provider` and
  `--use-wildcard`: there is nothing left for them to set. `install.sh` loses
  `--domain`, `--acme-email` and `--dns-provider`, along with the whole DNS
  questionnaire.

- **The heartbeat reports this server's address instead of its domain.** The domain was
  something this machine asserted; the address is something only it can see. `server_ip`
  is detected on each start and can be set in `agent.toml` when the detected one is not
  how the world reaches this server.

### Upgrading
Existing servers keep working. An old `agent.toml` still loads: unknown keys are
skipped rather than rejected, so `[sdk.dns]` is dropped outright and what remains of
`[sdk.proxy]` is parsed and never consulted again. Delete both — deleting `[sdk.dns]`
is what actually takes the token off the disk.

Then run `dooservice-agent enroll --force`, or `platform-domain` from the orchestrator,
to receive the platform domain. Until one of those happens the server keeps serving the
domain already in its database.

## [1.31.2] — 2026-08-21

### Fixed
- **Core 1.22.2**: the database health report's table query was ambiguous and came
  back empty. It works now — the size, the heaviest tables and the Odoo bloat checks
  all answer.

## [1.31.1] — 2026-08-21

### Fixed
- **Core 1.22.1**: the database health report now says why it could not read a
  database instead of only that it could not, and still reports the size when the
  database itself refuses a connection.

## [1.31.0] — 2026-08-21

### Added
- **Core 1.22.0**, which brings `query.db_health`: the agent can now be asked what is
  making an environment's Odoo database big — the heaviest tables, and the places Odoo
  grows on its own. Read-only; nothing is deleted from a customer's database on our
  say-so. The handler comes with the SDK, so there is nothing to configure here.

## [1.30.0] — 2026-08-20

### Removed
- **`dedicated` in `agent.toml`, and `--pool` in the installer.** They chose between
  taking work from a shared region queue and taking only what is addressed to this
  server. There is no shared pool any more, so there is one behaviour left — and the
  flag's default was the wrong one: an `agent.toml` that never mentioned it subscribed
  to the region.

  Orchestrator 15.0.0 stopped granting those subjects in the credentials it mints, so
  **an agent still subscribing to them fails on its next restart**. Only a server
  installed with `--pool` is affected; the installer has always written
  `dedicated = true` otherwise.

  Nothing has to be edited on an existing server: an unknown key in `agent.toml` is
  ignored, so the old line can stay or go.

### Changed
- Core packages move to 1.21.0.

## [1.29.0] — 2026-08-16

### Fixed
- **Core 1.20.2.** A submodule pinned outside its default branch — anything with
  `branch = v18.2` — failed the whole provision with `object not found - no match for
  id`, taking the environment down with it. Submodules are left to `git` now, which
  fetches the pinned commit shallowly instead of guessing at a branch tip.

### Changed
- `git` is required on the host, and the installer now installs it if missing.

## [1.28.0] — 2026-08-15

### Added
- **Core 1.20.0.** A submodule that refuses no longer takes the environment down with
  it: the ones that come are checked out, the rest are reported, and the new
  `submodule.sync` job finishes them once their keys are in place.

## [1.27.0] — 2026-08-13

### Added
- **The heartbeat names each environment it measured.** Two development environments
  on one project reported identically, so a storage breakdown could not tell them
  apart.

## [1.26.1] — 2026-08-13

### Fixed
- **1.26.0 would not start.** It carried core 1.18.0, whose `AgentTransport` had been
  reverted to a state from before credentials-only authentication, so every agent
  crash-looped with `auth_options() takes 1 positional argument but 3 were given`.
  Fixed in core 1.18.1.

## [1.26.0] — 2026-08-13

### Added
- **The heartbeat carries what each environment consumes**: workers, the Postgres
  database, the container filestore, and backups by where they are kept. This is what
  the platform will bill from, and it is reported rather than asked for — a server
  that is switched off answers no questions, and its data is still occupying disk.

  Sizes are measured hourly and repeated in between, because `du` walks every file in
  a filestore. A failure collecting usage costs the usage and never the heartbeat: an
  agent that went quiet over a filestore it could not measure would look offline,
  which is a worse lie than a missing sample.

## [1.25.1] — 2026-08-12

### Changed
- **The install summary says which queue the agent joined.** `--pool` decides one
  thing, and it is the one thing the install leaves no visible trace of: whether the
  daemon subscribes to `workers-<region>`, the shared queue every pool machine pulls
  from. The domain ends up in DNS and the credentials in the file, but that
  subscription lived only in `dedicated = …`.

## [1.25.0] — 2026-08-12

### Changed
- **The installer asks for everything again, on every server.** DNS and S3 were held
  back on a dedicated install, to be set from the dashboard once the server was
  claimed. That put the DNS account out of reach until after the proxy had already
  tried to use it: Traefik asks for certificates the moment it starts, so the first
  thing an owner saw was a certificate that would not issue, for a record nothing had
  created.

  A server is configured where it is installed now, pool or dedicated. The dashboard
  shows what a server is and lets its owner remove it.

## [1.24.0] — 2026-08-12

### Fixed
- **The agent could read its database and not write it.** The installer handed
  `/var/lib/dooservice` to the service user right after enrollment, then ran
  `bootstrap configure` and `bootstrap start` as root — which is where the database is
  created. So it ended up owned by root, while the daemon runs as `dooservice`.

  Readable but not writable is the worst shape for it: the agent started, connected
  and reported in as healthy, then failed the first time anything asked it to
  remember something. Saving settings from the dashboard came back as `attempt to
  write a readonly database`. The handover now happens after everything root does.

### Changed
- **`update.sh` repairs that ownership on the way past.** Every server installed
  before this version has it, and every server passes through an update eventually.

## [1.23.0] — 2026-08-12

### Fixed
- **A dedicated install ended without an agent running.** 1.22.0 stopped asking for
  the base domain, but `bootstrap configure` requires one, so the installer aborted
  there — before it ever started the daemon. The server enrolled, appeared in the
  dashboard, and then went offline.

  The domain is asked again. It is a property of the machine, like its address, and
  the proxy cannot come up without one: an install that ends with nothing serving is
  not an install.

### Changed
- `--pool` now decides only what it should: whether to ask for DNS and S3
  credentials. Those are secrets with their own screen, and asking for them over SSH
  means asking before anyone has explained why — so a server an organization owns
  waits for the dashboard. A pool machine has no dashboard offering them, because it
  hosts several organizations and one of them changing these would change them for
  the rest.
- Requires core 1.16.0.

---

## [1.22.0] — 2026-08-12

### Changed
- **The installer only asks about the domain, DNS and S3 with `--pool`.** Those are
  the dashboard's on a server an organization owns, so asking during install means
  asking someone to decide over SSH what they are about to be shown a screen for —
  and to hand over a DNS token before anyone has explained why.

  A pool machine still answers all of it here. It belongs to the platform, hosts
  several organizations at once, and has no dashboard to set them in: one tenant
  changing its proxy would be changing it for the rest.

- `dedicated` follows from the same flag rather than being hardcoded true. A pool
  machine pulls from its region's shared queue; a server an organization brought
  hears only what is addressed to it.

---

## [1.21.0] — 2026-08-12

### Added
- **`update.sh`**, published beside the installer:

      curl -fsSL https://get.dooservice.sh/update.sh | sudo bash

  There was no way to move a running server to a newer release short of curling a
  file over the binary by hand. This downloads, proves the new binary runs, replaces
  it in one move and restarts the daemon — a truncated download used to install
  happily and fail later with an error about anything but the download.

  Bash rather than a subcommand of the agent: the file being replaced is the one that
  would be doing the replacing.

---

## [1.20.0] — 2026-08-12

### Changed
- **`agent.toml` seeds the agent's settings, and stops there.** Proxy, DNS and S3 are
  copied into the agent's own database on first boot and are not read from the file
  again. A server an organization owns is configured from the dashboard after that;
  editing the file on a running agent changes nothing.

  On a shared pool machine the file remains the only place these are set. The
  dashboard does not offer them, because one tenant changing the proxy would be
  changing it for every other tenant on the same server.
- Requires core 1.15.0 and orchestrator 11.2.0.

---

## [1.19.2] — 2026-08-12

### Changed
- The installer no longer sets `DOOSERVICE_AGENT_CONFIG`. It pointed at
  `/var/lib/dooservice/agent.toml`, which is already where every command looks and
  where the installer writes — setting it said the default could not be trusted.
  Dropping the `--config` flags in 1.19.1 was the whole fix.

---

## [1.19.1] — 2026-08-12

### Fixed
- **The install died at its last step.** `bootstrap configure` and `bootstrap start`
  do not take `--config` — only `enroll`, `serve` and `agent install` do — so a run
  that had already claimed the server, written its config and installed the unit
  ended on `Unknown option: --config`.

  The flag is simply gone: `/var/lib/dooservice/agent.toml` is where the installer
  writes and where every command already looks.
- `useradd` warned on every install that uid 1500 is above `SYS_UID_MAX`. The fixed
  uid is deliberate — files in Docker volumes keep one owner across rebuilds — and
  `--no-create-home` with a nologin shell already gives what `--system` was there
  for, so `--system` is gone.

---

## [1.19.0] — 2026-08-12

### Changed
- **Releases are published to R2**, under `get.dooservice.sh`:

      install.sh
      agent/<version>/dooservice-agent
      agent/latest/dooservice-agent

  Every version keeps its own path, so an install can be pinned with
  `--agent-version` and a machine rebuilt next year gets the same binary; `latest`
  is the copy that moves. The installer is published from there too, beside the
  binary it installs — the two are one artefact, and someone running the current
  installer should never end up with last month's agent.

  This replaces the GitHub release as the download path. The repository is
  private, so a release asset needs a token an installer piped from curl cannot
  carry.
- Requires the repository variable `R2_BUCKET`, and the secrets `CLOUDFLARE_API_TOKEN`
  (with Workers R2 Storage: Edit) and `CLOUDFLARE_ACCOUNT_ID`.

---

## [1.18.0] — 2026-08-12
### Changed
- **The installer rewritten.** It claims the server first, so a spent or mistyped
  token costs seconds instead of a filled-in questionnaire, and everything after
  runs on a server that already has an identity. Then it asks only for what is
  genuinely the customer's: the domain their instances answer on, the public IP —
  detected, and offered as the default — and an email for certificate notices.
- **DNS and S3 are optional, and say so.** They were nine-provider menus in the
  middle of the flow; TLS works over HTTP-01 with no credentials at all, and
  backups stay on local disk unless asked otherwise. Both take flags for an
  unattended install.
- Every setting has a flag, so a fully non-interactive install is possible.
- `dooservice-agent enroll` takes `--orchestrator`, which is what lets the
  installer claim a server before writing any config.

### Fixed
- **The download never worked.** It pointed at `dooservice/dooservice-agent`,
  which is not the repository, over an unauthenticated `curl` against a private
  one. Both give 404. It now takes a URL, and refuses to install a file that does
  not run — a truncated download used to install happily and fail later with an
  error that said nothing about downloading.
- **Credentials were left owned by root.** Enrollment runs as root and the daemon
  does not, so the agent could not read its own identity. The data directory is
  handed over after enrolling.
- **The summary claimed success over a broken install.** A failed enrollment only
  warned, and the run ended in green on a server that could never connect. Each
  step now stops on failure and says what to run to recover.

---

## [1.17.0] — 2026-08-12

### Changed
- The `.creds` format is read from `dooservice_transport.credentials` instead of a
  local copy. The orchestrator writes these documents from a release that ships
  separately, so both sides now read the layout from one module. This agent keeps
  the part that is actually its own: when to ask for a replacement.
- Requires core `1.14.0`.

---

## [1.16.0] — 2026-08-12

### Removed
- **`nats_user`, `nats_password` and `enrollment_token` are gone from the config.**
  The server accepts a credentials file or nothing, so the first two could not
  connect. The token buys one enrollment and is refused ever after: it is an
  argument to `dooservice-agent enroll`, never a stored setting.

### Changed
- **The installer takes `--token` and `--orchestrator`** and calls
  `dooservice-agent enroll` between installing the unit and starting it. It no
  longer asks for NATS credentials — there are none to give — and writes none.
  Without a token it stays interactive as before.
- Requires core `1.13.0`.

### Fixed
- **1.15.0 claimed the installer did all of the above. It did not.** None of those
  edits reached `install.sh`, and the release went out describing behaviour that
  was not in it. The installer in this release is the one that release described.
- **`dooservice-agent enroll` was still broken.** 1.15.0 said it was fixed; the
  command was still calling a name that no longer existed and would have raised on
  every run. It is fixed and exercised here.

---

## [1.15.0] — 2026-08-12

Enrolling is a one-off act during install, not something the daemon redoes on
every boot. Moving it there left the old path behind; this removes it.

### Changed
- **The installer claims the server.** `install.sh` takes `--token` and
  `--orchestrator`, and calls `dooservice-agent enroll` between installing the unit
  and starting it. The token is never written anywhere: it buys one enrollment, is
  refused ever after, and what the agent keeps is the NATS identity it gets back.
  Without a token the installer is interactive exactly as before.
- **The installer no longer asks for NATS credentials when enrolling.** There are
  none to give — an enrolled server is issued its own.
- `AgentEnrollment` is replaced by `claim()`, which the `enroll` command drives.
  Unlike the daemon path it raises rather than starting unclaimed: it runs in front
  of someone who can read the reason and retry.

### Fixed
- **`dooservice-agent enroll` was broken in 1.14.0.** `EnrollmentClient.enroll()`
  began returning `Enrolled` and the command still treated it as the claim alone. It
  had no test, so 28 of them stayed green over a command that raised on every run;
  the path is covered now.
- `agent.example.toml` documented `nats_user`, `nats_password` and an
  `enrollment_token` the agent spent at startup. None of that had been true since
  1.13.0 — following the example produced an agent that could not connect.

### Removed
- The daemon no longer enrols at startup.

---

## [1.14.0] — 2026-08-12

### Added
- **The credential that comes with the claim.** `POST /agents/enroll` now answers with
  a NATS identity, and the agent stores it before recording the enrollment. Under
  operator mode this is the only chance a fresh server has to receive one: without a
  credential it cannot reach NATS, NATS is where every later one arrives, and the
  one-time token that would fetch another is already spent. Ordering matters — an
  enrollment recorded without the credential leaves an agent that believes it is
  claimed and can never connect.
- Requires an orchestrator that serves `nats_creds` on enrollment (8.5.0). Older ones
  simply omit the field and the agent behaves as before.

### Changed
- `EnrollmentClient.enroll()` returns `Enrolled` — the claim plus the credential —
  rather than the claim alone.
- The private-write helper is shared between enrollment and renewal instead of
  duplicated: create the file already private, then swap it into place.

---

## [1.13.1] — 2026-08-12

### Fixed
- **The binary could not use its credentials.** `nats-py` imports `nkeys` lazily, only
  when connecting with a credentials file, so PyInstaller never saw it and nothing
  declared it. The binary built and started fine and then died at connect with
  `No module named 'nkeys'` — on a server where nothing can be installed. `nkeys` is now
  declared by `dooservice-transport` (core 1.12.1) and listed in the spec's
  `hiddenimports`.

---

## [1.13.0] — 2026-08-11

### Added
- **Credential rescue on startup.** If the NATS credentials on disk are spent — or
  within a day of it — the agent asks the orchestrator for replacements over HTTPS
  before connecting. Renewals normally arrive over NATS weeks ahead of expiry, so this
  is for the agent that was powered off through every window: it cannot use NATS to
  ask, because its credentials are exactly what NATS is refusing. The lapsed
  credential authenticates the request; the private seed never leaves the machine,
  only the JWT half is sent. A failure is never fatal and leaves the existing file
  untouched, which may still have hours on it.

## [1.12.0] — 2026-08-11

### Added
- **`dedicated` config flag.** Set it on a server the customer owns. Such an agent
  takes only the work addressed to it: the region inbox is a queue shared by every
  agent in that region, so joining it would mean consuming other tenants' jobs. Under
  operator mode the agent's own credentials deny that subject outright — the flag keeps
  it from asking for something it will be refused, and must agree with what the
  orchestrator issued. Defaults to `false`, so nothing changes for the existing fleet.

### Changed
- **The daemon prefers issued credentials.** If a file exists at
  `{data_dir}/nats.creds` the agent connects with it and takes its own reply-inbox
  prefix; otherwise it uses the shared user and password exactly as before. The
  orchestrator delivers that file over NATS while the old credentials still work, so an
  agent picks its identity up on the next restart with nobody logging into the server.
- Updated `dooservice/core` to `1.12.0` — brings the `nats_credentials.set` job handler
  that stores the file, and `subjects.agent_inbox_prefix()`, which both sides derive the
  prefix from.

---

## [1.11.0] — 2026-08-11

### Changed
- Updated `dooservice/core` dependencies to `1.11.0` — picks up phase 1 of the NATS
  operator-mode migration: `auth_options()` in `dooservice-transport` plus the new
  `creds_path`, `inbox_prefix` and `dedicated` options on `AgentTransport`. Nothing
  changes for the agent yet; it still connects with the shared user and password until
  the server config and the orchestrator's `nats.mode` flip together.

---

## [1.10.0] — 2026-08-06

### Added
- **`dooservice-agent enroll`** and startup enrollment: exchanges a one-time token,
  issued by the owning organization in the dashboard, for ownership of this agent. The
  orchestrator leaves every newly seen agent `unclaimed` — a heartbeat proves an agent
  exists, never who owns it — and an unclaimed agent hosts no projects.
- `orchestrator_url` and `enrollment_token` in `agent.toml`; the installer asks for both
  and skips them on platform-run servers.
- `agent_id` in `agent.toml`. It still defaults to the OS hostname, but self-hosted
  servers should set it: two customers can easily both own an `ubuntu-server`, and the
  orchestrator refuses to hand one organization an agent id another already owns.
- `tests/` with the enrollment suite (this repo had no tests before).

### Changed
- The daemon enrolls before connecting to NATS, once, recording the result in
  `{data_dir}/enrollment.json` so a restart never replays a spent token. A failed or
  unreachable enrollment is logged and startup continues: an agent that exits instead
  would be a server nobody can reach to fix.
- Nothing changes for agents this platform runs: leave `enrollment_token` empty and the
  agent behaves exactly as before.
- Requires an orchestrator that serves `POST /api/v2/agents/enroll`.


---

## [1.9.0] — 2026-06-21

### Changed
- Updated `dooservice/core` dependencies to `1.10.0` — picks up the `EnvProvisionArgs.base_workers` fix so new environments no longer provision with 0 Odoo workers

---

## [1.8.0] — 2026-06-20

### Changed
- Updated `dooservice/core` dependencies to `1.9.0` — picks up `EnvironmentConfig.auto_backup_enabled` and the `env.update_backup_policy` job

### Added
- `BackupScheduler.execute_backup()`: skips the scheduled daily backup when `environment.config.auto_backup_enabled` is `False`, so the orchestrator can disable automatic backups per plan without touching manual backups

---

## [1.7.1] — 2026-06-01

### Changed
- Updated `dooservice/core` dependencies to `1.8.1` — picks up the `/web/health` readiness check fix (prevents 404 on first load when re-creating an instance)

---

## [1.7.0] — 2026-06-01

### Changed
- Updated `dooservice/core` dependencies to `1.8.0` — picks up `EnvironmentService.wait_for_ssl()` and the new SSL readiness progress step in provision and clone job handlers

---

## [1.6.0] — 2026-05-26

### Added
- `secondary_domains: list[str]` support — agent reads `[sdk.proxy] secondary_domains` from config and passes it to `AgentTransport`, which includes it in every heartbeat so the orchestrator learns the full set of root domains served by this agent
- `agent.example.toml` documents the new `secondary_domains` field with an inline example
- Updated `dooservice/core` dependencies to `1.7.0`

---

## [1.5.0] — 2026-05-24

### Added
- `HeartbeatSender.collect_metrics()` now also reads `mem.used` and `mem.total` from `psutil.virtual_memory()` and sends them as `mem_used_gb` / `mem_total_gb` in every heartbeat
- Updated `dooservice-transport` dependency to `1.6.0`

---

## [1.4.0] — 2026-05-24

### Added
- `HeartbeatSender.collect_metrics()` now reads `cpu_percent`, `mem_percent`, `disk_used_gb`, `disk_total_gb` via `psutil` and includes them in every heartbeat
- Updated `dooservice/core` dependency to `1.5.0` — requires `AgentHeartbeat` with the 4 new resource fields

---

## [1.3.1] — 2026-05-24

### Fixed
- Updated `dooservice/core` dependency to `1.4.0` — binary now bundles `BackupRepository.get_latest()` and the updated `AgentTransport.send_heartbeat()` signature required by `HeartbeatSender`

---

## [1.3.0] — 2026-05-23

### Added
- `HeartbeatSender` class: replaces standalone `send_heartbeats` function — encapsulates process uptime tracking (`time.monotonic`) and backup status collection before every heartbeat publish
- Heartbeat now includes `uptime_seconds`, `last_backup_at`, `last_backup_ok` — orchestrator persists and exposes these for the admin health drill-down
- Updated `dooservice/core` dependency to `1.4.0`

---

## [1.2.0] — 2026-05-22

### Added
- Agent heartbeat now includes `base_domain` so the orchestrator can construct environment URLs per agent
- Updated `dooservice/core` dependency to `1.3.0`

---

## [1.1.2] — 2026-05-22

### Fixed
- Capture container now starts in release mode (`GIN_MODE=release`)
- Updated `dooservice/core` dependency to `1.2.2`

---

## [1.1.1] — 2026-05-22

### Fixed
- `--help` and `--version` now show the correct version instead of `0.0.0`
- Capture container now creates correctly on `bootstrap start` / `bootstrap rebuild`
- Updated `dooservice/core` dependency to `1.2.1`

---

## [1.1.0] — 2026-05-22

### Added
- Bootstrap now starts a **Capture** container (`ghcr.io/bluewave-labs/capture:latest`) as part of `bootstrap start`
- Capture domain is `{hostname}.{base_domain}` — unique per agent server, avoiding conflicts across multi-agent setups
- DNS A record for the capture domain is created automatically in Cloudflare on `bootstrap start`
- `bootstrap status` table now includes the capture service row with its domain
- `agent.toml` template and `agent.example.toml` include `capture_api_secret` and `capture_hostname` fields

### Changed
- Updated `dooservice/core` dependency to `1.2.0`

---

## [1.0.1] — 2026-05-22

### Changed
- Updated `dooservice/core` dependency to `1.1.0`
- Odoo containers now enforce swap disabled (`memswap_limit = mem_limit`) and CPU shares proportional to worker count via `OdooResourceLimits`
- Memory cap rounds up to the nearest GB instead of raw MB

---

## [1.0.0] — 2026-05-22

### Added
- **Backup scheduler**: daily automatic backups at 03:00 per-environment timezone for production environments only
  - Per-environment asyncio lock prevents concurrent scheduled + manual backup collisions
  - Up to `max_concurrent_backups` (default 3) backups in parallel across all environments
  - Previous day's backup file deleted (S3 or local) before creating the new one
  - DB records marked `DROPPED`, never deleted — permanent audit history
  - Invalid timezone strings fall back to UTC with a warning instead of crashing the agent
  - Graceful shutdown: waits up to 120 s for in-flight backups before releasing DB connections
  - Auto-unregisters environments that transition out of ACTIVE/PRODUCTION on the next cron fire
- **Interactive installer** (`install.sh`): one-command VPS setup with auto-detected Postgres/PgDog settings based on server RAM and CPU cores
- **Bootstrap CLI** (`bootstrap configure|start|stop|rebuild|status`): full infrastructure stack management
- **Proxy configuration** moved to `bootstrap configure` — single entry point for VPS setup
- Config auto-created from bundled template if no `agent.toml` is found at startup
- Standalone binary distribution via PyInstaller + GitHub Releases

### Changed
- CLI binary renamed from `doos-agent` to `dooservice-agent`
- Config env var renamed from `DOOS_AGENT_CONFIG` to `DOOSERVICE_AGENT_CONFIG`
- Default data directory: `~/.local/share/dooservice` → `/var/lib/dooservice`
- Repository split: shared packages moved to `dooservice/core`; agent repo now contains only the daemon

### Fixed
- Silent backup failures: exceptions are now logged with full context and the backup record is marked `FAILED` in DB
- Archived/deleted environments: scheduler auto-unregisters jobs on the next cron fire instead of attempting backup
- `asyncio.create_task` references now stored to prevent garbage collection before completion
