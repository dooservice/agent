"""Shared infrastructure stack management (Postgres + PgDog + Traefik + Capture)."""

from __future__ import annotations

import sys

import cyclopts

from ...config import AgentConfig
from ...enrollment import ProxySettings
from ...network import resolve_server_ip
from ..context import open_sdk
from ..errors import ExitCode
from ..output import output

app = cyclopts.App(name="bootstrap", help="Manage the shared infrastructure stack")


@app.command
async def configure() -> None:
    """Apply the domain and TLS settings the orchestrator handed this server.

    They arrive when the server is enrolled and are kept in `proxy.json`, so this
    reads rather than asks. Nothing here is a decision made on this machine any
    more: the platform owns one domain, names every server under it, and holds the
    DNS credentials that write the records — which is why there is no
    --dns-provider flag to pass a token to.

    Run `enroll` first. Afterwards the orchestrator pushes changes over NATS, and
    this only runs again on a reinstall.
    """
    settings = AgentConfig.load()
    proxy = ProxySettings.load(settings.sdk.data_dir)
    if proxy is None:
        output.error("This server has not been enrolled, so it has not been told which domain it serves.")
        output.info("  Claim it first:  dooservice-agent enroll --token <token>")
        sys.exit(ExitCode.USAGE_ERROR)

    if not proxy.base_domain:
        output.warn("The orchestrator has no platform domain configured; starting without TLS.")

    server_ip = await resolve_server_ip(settings.server_ip)

    async with open_sdk() as sdk:
        proxy_config = await sdk.bootstrap.configure(
            base_domain       = proxy.base_domain,
            secondary_domains = proxy.secondary_domains,
            acme_email        = proxy.acme_email,
            staging           = proxy.staging,
            dashboard_enabled = proxy.dashboard_enabled,
            dashboard_domain  = proxy.dashboard_domain,
            server_ip         = server_ip,
        )

    output.success(f"Proxy configured for '{proxy_config.base_domain}'.")
    if proxy_config.tls.enabled:
        suffix = ", staging" if proxy_config.tls.staging else ""
        output.info(f"  TLS: HTTP-01 ({proxy_config.tls.acme_email}{suffix})")
    else:
        output.info("  TLS: disabled (HTTP only)")
    output.info("  Run 'bootstrap start' to bring up the full stack.")


@app.command
async def start() -> None:
    """Start Postgres, PgDog, Traefik and Capture in order."""
    async with open_sdk() as sdk:
        with output.status("Starting stack..."):
            await sdk.bootstrap.ensure_running()
    output.success("Stack running.")


@app.command
async def stop() -> None:
    """Stop Capture, Traefik, PgDog and Postgres in reverse order."""
    async with open_sdk() as sdk:
        with output.status("Stopping stack..."):
            await sdk.bootstrap.stop()
    output.success("Stack stopped.")


@app.command
async def destroy() -> None:
    """Remove all stack containers (data volumes are preserved)."""
    async with open_sdk() as sdk:
        with output.status("Removing stack containers..."):
            await sdk.bootstrap.destroy()
    output.success("Stack containers removed. Data volumes are intact.")


@app.command
async def rebuild() -> None:
    """Recreate all stack containers with the current config (data preserved)."""
    async with open_sdk() as sdk:
        with output.status("Rebuilding stack..."):
            await sdk.bootstrap.destroy()
            await sdk.bootstrap.ensure_running()
    output.success("Stack rebuilt with current configuration.")


@app.command
async def status() -> None:
    """Show the status of all infrastructure services."""
    async with open_sdk() as sdk:
        pg_status, pgdog_status, proxy_status, capture_status = await sdk.bootstrap.status()

    table = output.table(["Service", "Status", "Container ID"])
    for svc in (pg_status, pgdog_status):
        state     = "[green]running[/green]" if svc.running else "[red]stopped[/red]"
        container = svc.container_id[:12] if svc.container_id else "-"
        table.add_row(svc.name, state, container)

    proxy_state     = "[green]running[/green]" if proxy_status.running else "[red]stopped[/red]"
    proxy_container = proxy_status.container_id[:12] if proxy_status.container_id else "-"
    table.add_row("traefik", proxy_state, proxy_container)

    capture_state     = "[green]running[/green]" if capture_status.running else "[red]stopped[/red]"
    capture_container = capture_status.container_id[:12] if capture_status.container_id else "-"
    capture_domain    = sdk.bootstrap.capture.domain
    capture_label     = f"capture ({capture_domain})" if capture_domain else "capture"
    table.add_row(capture_label, capture_state, capture_container)

    output.render(table)
