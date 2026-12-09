# gitd on dooservice servers

[gitd](https://github.com/dooservice/gitd) stores the local copies of git repositories: one
**pool** per repository and the **workspaces** of each environment, which take their objects
from the pool. gitd is generic and knows nothing about dooservice. Everything that is
dooservice-specific (paths, user, service, which credential opens each repository) is decided
and written by this agent. This document explains how.

gitd's own design is in its
[`docs/DESIGN.md`](https://github.com/dooservice/gitd/blob/main/docs/DESIGN.md).

## Installation

- **Binary.** `platform.toml` → `[gitd] version` pins the version. The agent release downloads
  `gitd-linux-amd64` from that gitd release, verifies its checksum, publishes it next to its
  own as `dooservice-gitd` and names it, with its hash, in the **same signed manifest**. The
  updater installs it at `/usr/local/bin/dooservice-gitd` when its hash changes, restarts the
  service and goes back to the previous one if the new one does not respond
  ([updates.md](updates.md)).
- **Service.** `agent install` writes `dooservice-gitd.service`
  (`templates/dooservice-gitd.service`): the same user as the environment files
  (`dooservice`), `ProtectSystem=strict`, `PrivateTmp`, and write access only to its state and
  its roots.
- **Configuration.** `agent install` writes `/etc/dooservice/gitd.toml` from the agent's data
  directory:

  ```toml
  socket = "/run/dooservice/gitd.sock"
  state = "/var/lib/dooservice/gitd"
  roots = ["/var/lib/dooservice/projects"]
  ```

  The remaining keys take gitd's default value. The socket is **always written**: gitd's
  default is `/run/gitd/gitd.sock`, which the service cannot create. Because the updater runs
  `agent install` before installing the new gitd, a server already has the socket in its
  configuration when it receives a gitd that does not take it for granted.

## Paths

```
/var/lib/dooservice/projects/<project>/<env>/addons            (the project repository)
/var/lib/dooservice/projects/<project>/<env>/extra-addons/<x>  (the added addons)
```

## Credentials

Each request carries its credentials, each one bound to a URL prefix. gitd uses the most
specific one that opens the repository, and only that one. The agent chooses which one
according to what GitHub says about the repository:

| Repository | Credential | Transport |
|---|---|---|
| Public | The project key (empty prefix) | SSH |
| Private, administered by the account | Its own deploy key | SSH |
| Private, the account is only a collaborator | The account token | HTTPS |

The deploy keys are the ones the agent generates, and the token is the OAuth token of the
connected account.

## The client

The agent speaks the Connect protocol in JSON over `httpx`, which it already ships and which
speaks to Unix sockets with nothing else. A unary call is a POST, and a server stream is a POST
whose response is a sequence of JSON messages prefixed with their length. This way the agent
binary does not carry a gRPC stack, and the messages are `msgspec` structs that mirror the
`.proto` (`dooservice_git.gitd.GitdClient`). `ServerService.Info` says whether the installed
gitd is compatible.

## Transition and existing clones

The agent uses gitd when it responds and its version is compatible. Otherwise, it does the git
work itself, as before. An agent setting forces one or the other. Clones that already existed
are adopted (`Adopt`) the first time they are touched.

## Consoles

An operator console mounts the working copy read-write and runs git inside it, so it also
mounts the pools directory read-only at the same path. When the console closes, the agent's
working-copy guardian removes the link from the copy to its pool and writes it again from what
the agent knows: the repository the copy is said to be of, the pool of that repository and the
pool's own `shallow`. Never from what the console left behind. A submodule's link is kept only
when it points to a real pool, which the console could only read.

## Publishing

`Publish` pushes what a console committed in a development environment to a new branch.
Afterwards the agent opens the pull requests, with titles written by an AI agent in the console
or, if nobody wrote any, made from the subjects of the new commits that gitd returns.
`dooservice publish` in the console and the panel button take the same path. The orchestrator
only decides who is allowed, and only in development environments: nothing reaches an
environment until a pull request is merged.

## Errors and health

- The agent converts the reason of each gitd failure (`AUTH_REQUIRED`, `NOT_FOUND`, `BUSY`…)
  into a code that the panel already knows how to say in the user's language.
- Each heartbeat says whether gitd is installed, which version responds and how much disk its
  pools use, and the server page in the panel shows it. A gitd that does not respond is shown,
  but does not trigger alarms: in the meantime the server does its own git work.
- A server serves a single customer, so a pool never mixes credentials of different customers.
