# Server updates

How an update reaches customer servers without logging in to any of them, and what to do when
something fails. Docker images have their own document: [images.md](images.md).

## In one page

1. Everything that runs on a server travels in **one platform**: a signed manifest with the
   agent version, the gitd version and the version of each image. It is named by its month and
   its number: **`2026.10.3`** is the third one of October 2026.
2. A new platform starts in **`canary`** and advances on its own, once an hour, if its servers
   are doing well:

   | Ring | Who | Minimum time |
   |---|---|---|
   | `canary` | Our servers with customers, in `platform.toml` → `[rings] canary` | 24 h |
   | `early` | Customers who checked "Receive updates earlier" | 48 h |
   | `stable` | Everyone | — |

3. If a server that already has it fails, **it halts itself** and GitHub sends an email.
4. Each server installs it in its **maintenance window**. The agent restarts as soon as it has
   no jobs, because that cuts nothing off.
5. Odoo environments are **never restarted by surprise**: they take their new image on
   deployment, with "Apply now", or in the window after 14 days.

## Servers installed on their own

A server installed with its own orchestrator follows the same official channel: it reads the
platform signed by Dooservice from `get.dooservice.sh` and only trusts that signature. It is in
neither `canary` nor `early`, whatever its name: those rings belong to the manifest's `fleet`,
the orchestrator in `platform.toml` → `[rings] fleet`, so a platform reaches it once it reaches
everybody, after it has gone through our servers and the brake. "Update now" does not skip the
ring there. With automatic updates off, it takes only what the platform makes mandatory.

## Commands

All of them from this folder:

| Command | What it does |
|---|---|
| `make bump VERSION=1.104.0` | New agent: tests, builds, uploads and creates a new platform in `canary`, with the published images |
| `make images` | New images: a new platform in `canary` with those in `platform.toml` and the same agent |
| `make status` | Which platform is published, in which ring, since when and when it moves to the next one |
| `make promote RING=early` | Advances it to `early` or `stable` without waiting; it also resumes a halted one |
| `make security` | A security fix: to everyone now, without waiting for windows, and nobody below this agent |
| `make halt` | Halts it wherever it is |
| `make rollback PLATFORM=2026.10.2` | Goes back to the images of that platform, in the same ring. The agent does not go back: it is fixed with another `make bump` |
| `make rollout` | Runs the hourly pass right now |

None of them installs anything: they only move the permission. Each server applies it in the
next hour.

## What is in `platform.toml`

```toml
[gitd]
version = "0.4.0"                       # the gitd that travels with the agent

[rings]
canary = ["dooservice-agent-1"]         # our servers: panel identifier

[infrastructure]                        # postgres, pgdog, traefik
[odoo]                                  # one image per Odoo version
[operator]                              # the console of each version
```

Changing gitd or the `canary` list means editing this file and uploading it; it applies with
the next platform or promotion. Images go by tag and are pinned by digest when signing.

## To avoid waiting

| You want | You do |
|---|---|
| A server now, without waiting for its window | "Update now" in its panel page |
| An environment with its new image | "Apply now" in the environment settings |
| Everyone with permission, installing tonight | `make promote RING=stable` |
| Everyone now, for security | `make bump` with the fix and then `make security` |

`make security` does not restart Odoo environments outside their window: it only removes their
14-day wait. Nor does it skip the test before publishing.

## Schedules of each server

From the panel, in the server page:

| Setting | What it decides | Default |
|---|---|---|
| Time zone | In which time the window is read | The server's system time zone |
| Automatic updates | Off: only what is mandatory or requested from the panel | On |
| Maintenance window | When PostgreSQL, PgDog and Traefik are changed, and environments are renewed | 02:00–05:00 |
| Receive updates earlier | Joins the `early` ring | No |

## The brake

Before moving to the next ring, the hourly pass asks the orchestrator about the servers that
already have it and halts it if any of them undid a step, if more than 5 % stopped giving
signals, or if their jobs fail more than twice as often as the previous week. A halted
platform continues with `make promote RING=…` once it is understood what happened, or with a
`make bump` that fixes it.

## The test before publishing

`make bump` publishes nothing until the agent that servers run today upgrades to the new
version on a GitHub machine with systemd, as it will on each server. The agent's database
migrations also have their own test in the core: a required column without a default value in
the database does not pass.

## If something fails

| Symptom | Where to look |
|---|---|
| The version does not reach a server | `make status` (did its ring arrive?), its window, whether it has automatic updates off, and its disk in the panel |
| The rollout halted | The GitHub email and the "Decide" step of the pass; then the server in the panel |
| A component went back | `journalctl -u dooservice-agent` on that server; it is retried with the next platform |
| The release failed in the test | The "Upgrade test" step; nothing was published |

On a server, if you need to log in:

```bash
dooservice-agent update status                 # version, last healthy one, whether it went back
journalctl -u dooservice-agent-update -n 100   # the updater
journalctl -u dooservice-agent -n 200          # the agent and the platform
dooservice-agent images                        # the images and their state
```

## Rules to avoid breaking anyone

- In the manifest and in the protocol, fields are only **added**, with a default value. An old
  agent ignores what it does not know: that is why `stable` is written `all` in the manifest.
- New things are announced as a capability in the heartbeat and the panel only offers them
  where they exist.
- A breaking change goes in three platforms: the new next to the old, the new by default, and
  the removal of the old with `make security`.

## Configuration

On GitHub, repo `dooservice/agent`: the secrets `AGENT_SIGNING_KEY`, `GH_PAT`,
`CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` and `ROLLOUT_TOKEN`, and the variables
`R2_BUCKET` and `ORCHESTRATOR_URL`. In the orchestrator, `[agents] releases_url` and
`rollout_token`.

## Where everything is

| What | Where |
|---|---|
| What is shipped and to whom first | `platform.toml` |
| Signing, rings, brake, name, status | `scripts/sign_release.py`, `manifest_writer.py`, `release_rings.py`, `rollout.py`, `platform_status.py` |
| Workflows | `.github/workflows/release.yml` (agent), `platform.yml` (everything else), `rollout.yml` (hourly) |
| Manifest | core: `dooservice_transport/manifest.py`, `platform.py` |
| Updater on the server | `src/dooservice_agent/updates/` |
| Per-server state, brake, alerts | orchestrator: `modules/agents/`, `modules/alerts/detector.py` |
