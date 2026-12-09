# Contributing to dooservice agent

## Before you start

- **Pull requests from outside contributors are not accepted for now.** Only maintainers
  push to this repository, and every change to `main` and to a release tag goes through
  them.
- **When contributions open**, every contributor signs the
  [Contributor License Agreement](CLA.md) before a pull request is reviewed. A pull request
  from someone who has not signed it is closed without review.
- **Bugs and ideas**: write to <support@dooservice.sh> with the version, what you did, what
  you expected and what happened, and the relevant logs.
- **Vulnerabilities**: see [SECURITY.md](SECURITY.md).

## Table of Contents

- [Before you start](#before-you-start)
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Submitting Changes](#submitting-changes)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)
- [Coding Standards](#coding-standards)

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md).
Please report unacceptable behavior to <support@dooservice.sh>.

## Getting Started

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- Docker
- Git

### Setup

```bash
git clone https://github.com/dooservice/agent.git dooservice-agent
cd dooservice-agent
make install
```

This installs all dependencies and sets up pre-commit hooks.

## Development Workflow

### Running tests

```bash
make test          # All tests with coverage
make test-fast     # Quick tests, stop on first failure
make test-verbose  # Verbose output
```

### Code quality

```bash
make lint          # Run ruff linter
make lint-fix      # Auto-fix linting issues
make format        # Format code with ruff
make check         # Run all quality checks
```

### Type checking

```bash
make typecheck     # Run basedpyright
```

### Building locally

```bash
make compile       # Compile standalone binary with PyInstaller
```

## Submitting Changes

For maintainers, and for contributors once contributions open and their CLA is signed:

1. Create a branch from `main`: `git checkout -b feat/my-feature`
2. Make your changes, with their tests
3. Run quality checks: `make check test`
4. Commit using [Conventional Commits](https://www.conventionalcommits.org/):
   - `feat: add backup compression support`
   - `fix: resolve container cleanup on failed creation`
5. Open a pull request with one change in it

## Reporting Bugs

**Security vulnerabilities**: never in public. See [SECURITY.md](SECURITY.md).

For other bugs, write to <support@dooservice.sh> with:

- Steps to reproduce
- Expected vs actual behavior
- Agent version, OS, Docker version
- Relevant logs or error messages

## Suggesting Features

Write to <support@dooservice.sh> with what you need and why.

## Coding Standards

### Style

- **Formatter/Linter**: [Ruff](https://docs.astral.sh/ruff/) (configured in `pyproject.toml`)
- **Line length**: 120 characters
- **Type hints**: Required for all public APIs
- **Type checker**: [basedpyright](https://github.com/DetachHead/basedpyright) in standard mode

### Architecture

This project uses a **workspace monorepo** with `uv`. Each package in `packages/` has a single responsibility:

| Package | Responsibility |
|---------|---------------|
| `dooservice-models` | Domain types (msgspec Structs) |
| `dooservice-packet` | JWE encrypted protocol |
| `dooservice-docker` | Docker container management |
| `dooservice-postgres` | PostgreSQL + PgDog lifecycle |
| `dooservice-instance` | Instance lifecycle |
| `dooservice-backup` | Backup/restore operations |
| `dooservice-addons` | GitHub addon management |
| `dooservice-dns` | DNS management |
| `dooservice-health` | Health checks |
| `dooservice-proxy` | Traefik reverse proxy |
| `dooservice-s3` | S3/MinIO storage |
| `dooservice-db-agent` | SQLite persistence |
| `dooservice-sdk` | Unified async facade |
| `dooservice-cli` | CLI interface (cyclopts) |
| `dooservice-agent` | WebSocket agent (main entry) |

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <description>

[optional body]
```

Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`, `ci`

Scope: package name without `dooservice-` prefix (e.g., `instance`, `backup`, `cli`)

## License

Contributions are licensed under the
[GNU Affero General Public License v3.0 or later](LICENSE), like the rest of the repository,
and under the terms of the [Contributor License Agreement](CLA.md) their author signed.
The Dooservice name and logo are not part of the license: see [TRADEMARK.md](TRADEMARK.md).
