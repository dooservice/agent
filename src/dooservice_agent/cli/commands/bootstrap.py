"""Shared infrastructure stack management (Postgres + PgDog + Traefik)."""

from __future__ import annotations

import sys

import cyclopts

from dooservice_models import TlsMode

from ...config import AgentConfig
from ...enrollment import ProxySettings
from ...network import ServerAddress
from ..context import SdkContext
from ..errors import ExitCode
from ..output import output

app = cyclopts.App(name="bootstrap", help="Manage the shared infrastructure stack")


class BootstrapCommands:
    """The shared containers, all together."""

    @staticmethod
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

        server_ip = await ServerAddress.resolve_server_ip(settings.server_ip)

        async with SdkContext.open_sdk() as sdk:
            proxy_config = await sdk.bootstrap.configure(
                base_domain=proxy.base_domain,
                secondary_domains=proxy.secondary_domains,
                acme_email=proxy.acme_email,
                staging=proxy.staging,
                dashboard_enabled=proxy.dashboard_enabled,
                dashboard_domain=proxy.dashboard_domain,
                server_ip=server_ip,
                tls_mode=proxy.tls_mode or TlsMode.ACME_HTTP,
            )

        output.success(f"Proxy configured for '{proxy_config.base_domain}'.")
        if not proxy_config.tls.enabled:
            output.info("  TLS: disabled (HTTP only)")
        elif proxy_config.tls.mode == TlsMode.SUPPLIED:
            output.info("  TLS: certificate issued by the orchestrator (private network)")
        else:
            suffix = ", staging" if proxy_config.tls.staging else ""
            output.info(f"  TLS: HTTP-01 ({proxy_config.tls.acme_email}{suffix})")
        output.info("  Run 'bootstrap start' to bring up the full stack.")

    @staticmethod
    @app.command
    async def start() -> None:
        """Start Postgres, PgDog and Traefik in order."""
        async with SdkContext.open_sdk() as sdk:
            with output.status("Starting stack..."):
                await sdk.bootstrap.ensure_running()
        output.success("Stack running.")

    @staticmethod
    @app.command
    async def stop() -> None:
        """Stop Traefik, PgDog and Postgres in reverse order."""
        async with SdkContext.open_sdk() as sdk:
            with output.status("Stopping stack..."):
                await sdk.bootstrap.stop()
        output.success("Stack stopped.")

    @staticmethod
    @app.command
    async def destroy() -> None:
        """Remove all stack containers (data volumes are preserved)."""
        async with SdkContext.open_sdk() as sdk:
            with output.status("Removing stack containers..."):
                await sdk.bootstrap.destroy()
        output.success("Stack containers removed. Data volumes are intact.")

    @staticmethod
    @app.command
    async def rebuild() -> None:
        """Recreate all stack containers with the current config (data preserved)."""
        async with SdkContext.open_sdk() as sdk:
            with output.status("Rebuilding stack..."):
                await sdk.bootstrap.destroy()
                await sdk.bootstrap.ensure_running()
        output.success("Stack rebuilt with current configuration.")

    @staticmethod
    @app.command
    async def status() -> None:
        """Show the status of all infrastructure services."""
        async with SdkContext.open_sdk() as sdk:
            pg_status, pgdog_status, proxy_status = await sdk.bootstrap.status()

        table = output.table(["Service", "Status", "Container ID"])
        for svc in (pg_status, pgdog_status):
            state = "[green]running[/green]" if svc.running else "[red]stopped[/red]"
            container = svc.container_id[:12] if svc.container_id else "-"
            table.add_row(svc.name, state, container)

        proxy_state = "[green]running[/green]" if proxy_status.running else "[red]stopped[/red]"
        proxy_container = proxy_status.container_id[:12] if proxy_status.container_id else "-"
        table.add_row("traefik", proxy_state, proxy_container)

        output.render(table)
