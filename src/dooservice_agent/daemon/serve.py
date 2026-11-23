"""Agent daemon — connects to NATS, dispatches jobs, and sends heartbeats."""

from __future__ import annotations

import asyncio
import contextlib
import logging
from pathlib import Path
import shutil
import sys
import time

from dooservice_git.gitd import GitdClient
from dooservice_transport.agent import AgentTransport
from dooservice_transport.protocol.messages import EnvironmentUsage, GitdState, JobSubmit
from dooservice_transport.subjects import Subjects
from dooservice_transport.tls import NatsTls

from dooservice_db_agent.repositories import EnvironmentRepository
from dooservice_models import EnvironmentMode, LifecycleState
from dooservice_protocol import AgentCapability, Failure
from dooservice_protocol.jobs import JobKind
from dooservice_sdk import DooServiceSDK
from dooservice_sdk.connect import ConnectConfiguration
from dooservice_sdk.console import ConsoleManager, OperatorImages
from dooservice_sdk.environments.conf_refresh import ConfRefresh
from dooservice_sdk.environments.isolation import DatabaseIsolation
from dooservice_sdk.jobs.dispatcher import WorkflowDispatcher
from dooservice_sdk.jobs.failures import JobFailures
from dooservice_sdk.nats_endpoint import NatsEndpoint
from dooservice_sdk.sealing import Sealing
from dooservice_sdk.status import StatusPages

from ..config import AgentConfig
from ..credentials import CredentialRenewal
from ..network import ServerAddress
from ..updates import FailedRelease, HealthReport, UpdateRequest, UpdaterPaths
from .connect_key import ConnectKey
from .constants import (
    AGENT_VERSION,
)
from .metrics import ServerMetrics
from .nats_addresses import NatsAddresses
from .platform import PlatformWatcher
from .scheduler import BackupScheduler
from .work import WorkInProgress

log = logging.getLogger(__name__)


class RetiredCases:
    """What the AI cases left on this server, removed the first time it starts without them.

    Each case kept its conversation and the table that turns placeholders back into
    real names, emails and tax ids. Nothing reads them any more, and personal data that
    serves no purpose is not something to leave lying on a customer's disk.
    """

    @staticmethod
    def remove(data_dir: Path) -> None:
        cases = data_dir / "cases"
        if cases.exists():
            shutil.rmtree(cases, ignore_errors=True)
            log.info("Removed what the retired AI cases left in %s", cases)


class HeartbeatSender:
    def __init__(
        self,
        transport: AgentTransport,
        interval: int,
        sdk: DooServiceSDK,
        consoles: ConsoleManager,
        platform: PlatformWatcher,
        work: WorkInProgress,
    ) -> None:
        self.transport = transport
        self.interval = interval
        self.sdk = sdk
        self.consoles = consoles
        self.platform = platform
        self.work = work
        self.start_time = time.monotonic()
        self.docker_root = ""

    async def run(self) -> None:
        while True:
            try:
                metrics = await ServerMetrics.read(self.start_time, await self.data_root())
                gitd = await self.gitd_state()
                await self.transport.send_heartbeat(
                    uptime_seconds=metrics.uptime_seconds,
                    last_backup_at=metrics.last_backup_at,
                    last_backup_ok=metrics.last_backup_ok,
                    cpu_percent=metrics.cpu_percent,
                    mem_percent=metrics.mem_percent,
                    mem_used_gb=metrics.mem_used_gb,
                    mem_total_gb=metrics.mem_total_gb,
                    disk_used_gb=metrics.disk_used_gb,
                    disk_total_gb=metrics.disk_total_gb,
                    usage=await self.collect_usage(),
                    capabilities=self.capabilities(),
                    sealing_key=Sealing(self.sdk.config.data_dir).public(),
                    agent_version=AGENT_VERSION,
                    update_failed=FailedRelease.read(),
                    gitd=gitd,
                    platform=await self.platform.live_state(gitd),
                    running_jobs=self.work.jobs(),
                    infrastructure=await self.infrastructure(),
                )
                self.report_healthy()
                self.work.report()
            except Exception:
                log.exception("Failed to send heartbeat")
            await asyncio.sleep(self.interval)

    @staticmethod
    def report_healthy() -> None:
        """What the updater waits for after a restart: this version, connected and heard."""
        try:
            HealthReport.write(AGENT_VERSION)
        except OSError:
            log.warning("Could not write the health report the updater reads", exc_info=True)

    async def gitd_state(self) -> GitdState:
        """Whether gitd is in place and answering, for the panel to say so. One that does
        not answer is not an alarm: this server does its git itself meanwhile."""
        answer = await GitdClient(self.sdk.config.gitd_socket).info()
        if answer is None:
            return GitdState(installed=UpdaterPaths.GITD_BINARY.exists())
        return GitdState(
            installed=UpdaterPaths.GITD_BINARY.exists(),
            version=answer.version,
            pools_bytes=answer.pools_bytes,
        )

    def capabilities(self) -> list[str]:
        """What this agent can do beyond the baseline, judged by the live connection.

        A console needs grants on subjects older credentials do not carry, and the
        connection keeps the JWT it authenticated with until it next reconnects.
        Advertising one without the grants would offer the dashboard a tab that opens
        and never draws.

        Operator consoles are announced per Odoo version, and only once that version's
        image is on this server: the first one would otherwise sit through the pull.

        Forgetting the history of retired backups, testing that a backup restores,
        restoring from a place somebody picks and cloning from a backup are announced
        always: they need nothing the connection may lack, only an agent recent enough to
        know what they mean, and so are reaching an environment's Odoo through the ORM and AI
        agents' workspaces of a project's code. So are results that carry this agent's id,
        which the orchestrator answers by narrowing what this agent may publish to its own
        results. `nats/tls` says the connection to NATS is
        encrypted, which the platform counts before it closes its plain-text port.
        """
        consoles = self.consoles.capabilities() if self.transport.can_serve_consoles() else []
        if consoles:
            consoles = [*consoles, AgentCapability.PRODUCTION_CONSOLE]
        if NatsTls.encrypted(self.transport.nats_url):
            consoles = [*consoles, AgentCapability.NATS_TLS]
        return [
            *consoles,
            AgentCapability.BACKUP_HISTORY,
            AgentCapability.BACKUP_VERIFY,
            AgentCapability.BACKUP_ORIGIN,
            AgentCapability.BACKUP_EXPORT,
            AgentCapability.CLONE_FROM_BACKUP,
            AgentCapability.RESULTS,
            AgentCapability.PLATFORM,
            AgentCapability.SCHEDULE,
            AgentCapability.TAKE_NOW,
            AgentCapability.CONNECT,
            AgentCapability.STATUS_PAGES,
            AgentCapability.APPLY_SHARED,
            AgentCapability.COLLECTOR,
            AgentCapability.ODOO_QUERY,
            AgentCapability.WORKSPACES,
        ]

    async def infrastructure(self) -> dict[str, str] | None:
        """None, which says nothing, when Docker could not be asked."""
        try:
            return await self.sdk.usage.infrastructure()
        except Exception:
            log.exception("Failed to read the shared containers for heartbeat")
            return None

    async def data_root(self) -> str:
        """Asked once: where Docker keeps its data does not change while the agent runs."""
        if not self.docker_root:
            try:
                self.docker_root = await self.sdk.docker.root_dir()
            except Exception:
                log.warning("Could not ask Docker where it keeps its data", exc_info=True)
        return self.docker_root

    async def collect_usage(self) -> list[EnvironmentUsage]:
        """What the platform bills from. Reported on the heartbeat rather than asked
        for, because a server that is switched off answers no questions and its data
        is still occupying disk.

        A failure here costs the usage, never the heartbeat: an agent that stopped
        reporting because it could not measure a filestore would look offline."""
        try:
            return await self.sdk.usage.collect()
        except Exception:
            log.exception("Failed to collect usage for heartbeat")
            return []


class AgentDaemon:
    """The agent while it runs."""

    @staticmethod
    async def request_update(job: JobSubmit, transport: AgentTransport, platform: PlatformWatcher) -> None:
        """Hand the panel's "update now" to the root updater, which outlives this process, and
        take the published platform with it rather than wait for its ring."""
        await platform.take_now()
        try:
            UpdateRequest.write()
        except OSError as unwritable:
            await transport.report_failed(job.job_id, Failure(detail=f"could not ask the updater: {unwritable}"))
            return
        await transport.report_completed(job.job_id, {"requested": True, "from_version": AGENT_VERSION})

    @staticmethod
    async def apply_shared(job: JobSubmit, transport: AgentTransport, platform: PlatformWatcher) -> None:
        """The panel's «apply now» for the shared containers: they are replaced at once, each
        put back if it does not come up, as in the window."""
        try:
            state = await platform.shared_now()
        except Exception as failed:
            await transport.report_failed(job.job_id, JobFailures.of(failed))
            return
        await transport.report_completed(job.job_id, {"failed_step": state.failed_step})

    @staticmethod
    async def development_versions() -> set[str]:
        """The Odoo versions of this server's live development environments: the only ones
        operator consoles open on."""
        return {
            environment.odoo_version
            for environment in await EnvironmentRepository.list_all()
            if environment.mode == EnvironmentMode.DEVELOPMENT and environment.lifecycle_state == LifecycleState.ACTIVE
        }

    @staticmethod
    async def catch_up_environments(sdk: DooServiceSDK) -> None:
        """Catch up the environments with what this version gives them: the mounts of their
        addons, then the odoo.conf it writes.

        Runs beside the agent rather than before it: recreating a container takes as long as
        stopping it, and a server that comes back from an update should be answering the
        orchestrator while it does this, not missing from it. One after the other, so they
        never touch the same container at once.
        """
        try:
            await sdk.environments.remount_addons()
        except Exception:
            log.warning("Could not check the addon mounts of this server", exc_info=True)
        try:
            await ConfRefresh(sdk.environments, sdk.config.pgdog.default_pool_size).run()
        except Exception:
            log.warning("Could not bring the odoo.conf of this server's environments up to date", exc_info=True)
        try:
            await sdk.bootstrap.postgres.ensure_extensions()
        except Exception:
            log.warning("Could not check PostgreSQL's extensions", exc_info=True)
        try:
            await DatabaseIsolation(sdk.environments.pg).run()
        except Exception:
            log.warning("Could not close this server's databases to other roles", exc_info=True)
        try:
            live = {
                environment.id
                for environment in await EnvironmentRepository.list_all()
                if environment.lifecycle_state == LifecycleState.ACTIVE
            }
            await sdk.environments.networks.reconcile(live)
        except Exception:
            log.warning("Could not bring the environments' networks up to date", exc_info=True)

    @staticmethod
    def run(config_path: Path | None = None) -> None:
        config = AgentConfig.load(config_path)

        if not config.nats_url:
            print("ERROR: nats_url is required in config or DOOSERVICE_NATS_URL env var", flush=True)
            sys.exit(1)

        logging.basicConfig(
            level=logging.DEBUG if config.sdk.debug else logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
            stream=sys.stdout,
        )

        agent_id = config.resolve_agent_id()
        log.info("Agent ID: %s  Region: %s", agent_id, config.region or "(none)")

        with contextlib.suppress(KeyboardInterrupt):
            asyncio.run(AgentDaemon.serve(config, agent_id))

    @staticmethod
    async def serve(config: AgentConfig, agent_id: str) -> None:
        # Where to ask for somewhere to put a backup. The agent knows the orchestrator; the
        # SDK is what talks to it, and holds no credentials of its own to get there with.
        config.sdk.orchestrator_url = config.orchestrator_url

        sdk = DooServiceSDK(config.sdk)

        creds = config.sdk.nats_creds_path
        renewal = CredentialRenewal(creds, config.sdk.nats_seed_path, config.sdk.nats_url_path, config.orchestrator_url)
        await renewal.refresh_if_needed()
        creds_path = str(creds) if creds.exists() else ""
        if creds_path:
            log.info("Using issued NATS credentials at %s", creds)

        # The domain this server answers on used to be reported here, read out of the
        # local config. It arrives from the orchestrator now, so what goes up is the one
        # thing only this machine knows: where to point the records at it.
        server_ip = await ServerAddress.resolve_server_ip(config.server_ip)
        if server_ip:
            log.info("Reporting this server's address as %s", server_ip)

        transport = AgentTransport(
            nats_url=config.nats_url,
            agent_id=agent_id,
            region=config.region,
            server_ip=server_ip,
            creds_path=creds_path,
            inbox_prefix=Subjects.agent_inbox_prefix(agent_id) if creds_path else "",
        )
        scheduler = BackupScheduler(sdk, max_concurrent=config.max_concurrent_backups)

        async with sdk, scheduler:
            await NatsAddresses(config.nats_url, NatsEndpoint(config.sdk.nats_url_path).read()).connect(transport)
            assert transport.nc is not None
            images = OperatorImages(sdk.docker, AgentDaemon.development_versions, sdk.pins)
            consoles = ConsoleManager(agent_id, transport.nc, sdk.docker, config.sdk.consoles_dir, images)
            await consoles.recover()
            RetiredCases.remove(config.sdk.data_dir)
            dispatcher = WorkflowDispatcher(sdk, scheduler, consoles)
            platform = PlatformWatcher(config, agent_id, sdk, consoles)
            work = WorkInProgress(dispatcher, scheduler, platform)
            dispatcher.on_change = work.report
            sender = HeartbeatSender(transport, config.heartbeat_interval, sdk, consoles, platform, work)
            await dispatcher.settle_cut_off(transport.report_completed, transport.report_failed)

            background_tasks: set[asyncio.Task] = set()

            async def dispatch_job(job: JobSubmit) -> None:
                if job.kind == JobKind.AGENT_UPDATE:
                    await AgentDaemon.request_update(job, transport, platform)
                    return
                if job.kind == JobKind.PLATFORM_APPLY_SHARED:
                    shared = asyncio.create_task(AgentDaemon.apply_shared(job, transport, platform))
                    background_tasks.add(shared)
                    shared.add_done_callback(background_tasks.discard)
                    return
                task = asyncio.create_task(
                    dispatcher.run(
                        job_id=job.job_id,
                        kind=job.kind,
                        args=job.args,
                        on_progress=transport.report_progress,
                        on_completed=transport.report_completed,
                        on_failed=transport.report_failed,
                    )
                )
                background_tasks.add(task)
                task.add_done_callback(background_tasks.discard)

            await transport.start(
                async_handler=dispatch_job,
                sync_handler=dispatcher.handle_sync,
                describe=JobFailures.of,
            )

            heartbeat_task = asyncio.create_task(sender.run())
            images_task = asyncio.create_task(images.run())
            remount_task = asyncio.create_task(AgentDaemon.catch_up_environments(sdk))
            platform_task = asyncio.create_task(platform.run())
            connect_task = asyncio.create_task(
                ConnectKey(config.orchestrator_url, ConnectConfiguration(config.sdk.projects_dir)).run()
            )
            status_task = asyncio.create_task(StatusPages(sdk.bootstrap, sdk.status, config.sdk.certificates_dir).run())
            renewal_task = asyncio.create_task(renewal.keep_current())
            try:
                await asyncio.Event().wait()
            except (asyncio.CancelledError, KeyboardInterrupt):
                pass
            finally:
                heartbeat_task.cancel()
                images_task.cancel()
                remount_task.cancel()
                platform_task.cancel()
                connect_task.cancel()
                status_task.cancel()
                renewal_task.cancel()
                await consoles.shutdown()
                await transport.close()
