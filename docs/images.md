# The platform's Docker images

What a revision is, how it is built, how it reaches the servers, what state each image is in on
a server, and what to do, and what not to do, with them. The general update process is in
[updates.md](updates.md); if it is your first time, start with its section
[In one page](updates.md#in-one-page).

- [In one page](#in-one-page)
- [Which images belong to the platform](#which-images-belong-to-the-platform)
- [The revision](#the-revision)
- [Building](#building)
- [Pinning: the platform](#pinning-the-platform)
- [The pace](#the-pace)
- [On the server: the lifecycle of an image](#on-the-server-the-lifecycle-of-an-image)
- [Environments and their revision](#environments-and-their-revision)
- [Going back](#going-back)
- [Viewing and cleaning on a server](#viewing-and-cleaning-on-a-server)
- [What not to do](#what-not-to-do)
- [Where everything is](#where-everything-is)

---

## In one page

1. **Building** uploads each image with a **revision**, its date: `dooservice-odoo:18.0-20261010`.
   It reaches no server.
2. **Pinning** (`make images`) chooses which revisions the servers use and signs it: that is a
   platform. It is a decision, and the only one that changes images.
3. **Distributing**: the platform goes through the rings (`canary` → `early` → `stable`), with a
   brake.
4. **On the server**, the agent downloads each image by its revision, verifies its digest, and
   each container takes it on its own at its own time. Nothing is deleted while it is in use.

An agent fix (`make bump`) **never** changes an image: it carries those of the published
platform.

---

## Which images belong to the platform

| Image | What for | Versions |
|---|---|---|
| `ghcr.io/dooservice/dooservice-odoo` | Each Odoo environment | 16.0 to 20.0 |
| `ghcr.io/dooservice/dooservice-operator` | The console of a development environment | 16.0 to 20.0 |
| `ghcr.io/dooservice/dooservice-postgres` | The server's shared PostgreSQL | 16, 17, 18 |
| `ghcr.io/pgdogdev/pgdog` | The connection pooler | the pinned one, `v0.1.34` |
| `traefik` | The proxy | the pinned one, `v3.7.14` |

The first three are built in the `docker-images` repo. The last two belong to others and are
pinned by their version.

---

## The revision

A revision is **the date of a build**, as in the official Odoo images:

```
dooservice-odoo:18.0-20261010
dooservice-operator:18.0-20261010
dooservice-postgres:16-20261010
```

- A build gives **the same revision to all its images**.
- A revision **never moves**: what a platform pinned has to stay where it was. That is why, if
  there is a second build on the same day, it carries `-2`, then `-3`: `18.0-20261010-2`.
- Besides the revision, each build moves the usual tag (`18.0`). No server uses that tag: it
  only serves so that `platform.toml` says what to follow.
- Images from before this format have date and time (`18.0-20261009-0718`) and are still valid.

In the panel a revision is read by its date: `Odoo 18.0 · rev. 10 oct`.

---

## Building

Always on GitHub, never on a server: an Odoo image and its console are about 8 GB, and a
server's disk holds its customers' data.

```bash
gh workflow run build.yml --repo dooservice/docker-images                  # all
gh workflow run build.yml --repo dooservice/docker-images -f versions=18.0 # one version
gh workflow run build.yml --repo dooservice/docker-images -f postgres=false
```

The workflow (`docker-images/.github/workflows/build.yml`):

1. Decides the revision: today's date, or `-2`, `-3` if it already exists.
2. Builds each Odoo version on its own machine, and its console right after.
3. Builds Postgres 16, 17 and 18.
4. Uploads each image with its revision and with the usual tag.

After the build, and before pinning it, its entry is written in `docker-images/CHANGELOG.md`
with a `### Novedades` section: one line per change and per language (`- es:`, `- en:`),
written for the customer. `make images` does not sign a build without it, and the panel shows
it to the servers that receive that platform.

A build of a single version only creates that revision: the next platform may mix revisions
(18.0 from the 10th, the others from the 2nd), and its note says so.

---

## Pinning: the platform

```bash
cd dooservice-agent && make images
```

1. Reads `platform.toml`, which says what to follow: `dooservice-odoo:18.0`.
2. Asks the registry which digest that tag has now and which revision corresponds to it.
3. An image that did not change with respect to the published platform keeps its revision.
4. Signs the platform, saves it so it can be returned to, and publishes it in `canary`.
5. The run summary says what it brings, image by image:
   `odoo 18.0: 18.0-20261002 → 18.0-20261010`, `postgres: 16-20261002, unchanged`.

A server never downloads "the latest": it downloads exactly what the platform signed.

---

## The pace

| What | When |
|---|---|
| Image build and `make images` | Once a week, or every two |
| Agent release (`make bump`) | When needed; it does not change images |
| Urgent platform | Only for security |

Each new platform starts again at `canary`: if several are published a day, none matures in the
rings and nothing reaches the customers. Grouping is what makes the brake protect.

A platform with a new Odoo is **an Odoo update** for the customers: it is announced, tested
beforehand in an environment with Enterprise, and not mixed with agent changes.

---

## On the server: the lifecycle of an image

```
available → adopted → in use → previous → removed
```

| State | What it means |
|---|---|
| **Available** | Downloaded by its revision and with the digest verified. Before touching anything; it does not interrupt service |
| **Adopted** | The platform is adopted: everything new (environments, consoles, backups) is created with it |
| **In use** | A container uses it. It is not deleted, nor does it lose its name, while it is in use |
| **Previous** | The one from the previous platform, kept to go back. **Only for Odoo and Postgres** |
| **Removed** | Not pinned, not previous, not in use: the agent deletes it |

Rules the agent always follows:

- The images of the Odoo versions used by the server's environments are downloaded, along with
  the console images of its development environments. A new version is downloaded when the
  first environment with it is created, and first it is checked that there is room: if there is
  not, the environment is not created and says so.
- Before downloading anything it is checked that there are at least 5 GB free.
- Each image is seen by its revision, never by a digest, also in `docker ps`.
- Old consoles, Traefik and PgDog are deleted as soon as nobody uses them; for Odoo and
  Postgres the previous one is kept.
- Other people's images on the server are never looked at.

PostgreSQL, PgDog and Traefik are changed to their new revision in the maintenance window, one
at a time, checking that they respond and going back to the previous one if they do not.

---

## Environments and their revision

Each environment runs a revision. When the platform brings a new one for its Odoo version, the
environment takes it:

- on its **next deployment**, which already restarted it;
- in the **maintenance window**, if 14 days pass without deploying, with a prior backup in
  production;
- when someone presses **"Apply now"**.

If it does not start with the new one, it goes back on its own to the one it had and is not
tried again until the platform brings another (or someone presses "Retry").

In the panel, a line in the environment settings:

```
Odoo 18.0 · rev. 10 oct ✓
Odoo 18.0 · rev. 2 oct → 10 oct available         [Apply now]
Odoo 18.0 · rev. 2 oct · the 10 oct one did not start  [Retry]
```

---

## Going back

If a platform brought a bad image:

```bash
make rollback PLATFORM=2026.10.2
```

- It signs a new platform again with **the images** of that one, in the same ring the bad one
  had reached, so each server that took it goes back in less than an hour.
- Servers have the previous Odoo and Postgres image on disk: they go back without downloading.
- **The agent does not go back**: a server never installs an older agent. An agent failure is
  fixed forward, with another version.
- You can only go back to platforms published since they started being saved (since agent
  1.94.0).

---

## Viewing and cleaning on a server

```bash
dooservice-agent images         # each platform image and its state
dooservice-agent images clean   # deletes what is left over, without risk
```

```
Image                                              Id             Stands
ghcr.io/dooservice/dooservice-odoo:18.0-20261010   a88de5790871   pinned
ghcr.io/dooservice/dooservice-odoo:18.0-20261002   4a756bb1238d   previous
ghcr.io/dooservice/dooservice-odoo:18.0            476aa7a48a7b   in use
ghcr.io/dooservice/dooservice-odoo@sha256:5bd0…    5bd00a876acb   left over
```

`clean` deletes only what is `left over`: never what is pinned, previous, used by a container,
nor other people's images (neither another Traefik, nor the orchestrator).

---

## What not to do

- **`docker system prune --all` or `docker image prune -a` on a server.** They delete what the
  agent has just downloaded for the next window, remove the name of what is in use and force it
  to download everything again. That is what `dooservice-agent images clean` is for.
- **`docker rmi` by hand** on platform images. With Docker 29, removing the name by digest of an
  image also removes its revision.
- **Building images on a server.** They fill the disk; they are built on GitHub.
- **Moving a revision** (uploading `18.0-20261010` again with other content). A server that
  pinned it would no longer find it; a new build carries `-2`.

---

## Where everything is

| What | Where |
|---|---|
| Building and the revision | `docker-images/.github/workflows/build.yml`, `*/build.sh` |
| What to follow | `dooservice-agent/platform.toml` |
| Pinning, saving and the note | `dooservice-agent/scripts/platform_images.py`, `manifest_writer.py`, `published.py` |
| Going back | `dooservice-agent/.github/workflows/platform.yml` (`action=rollback`) |
| Downloading, naming, removing | core: `dooservice_docker/client.py` (`ensure_image`), `images.py` (`remove_unused`) |
| The lifecycle on the server | core: `dooservice_sdk/platform/` (`pins.py`, `convergence.py`, `downloads.py`) |
| `images` and `images clean` | core: `platform/inventory.py`; agent: `cli/commands/images.py` |
| The environment line in the panel | app: `modules/environments/components/odoo_image_card.tsx` |
