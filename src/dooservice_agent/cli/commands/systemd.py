"""Agent daemon management via systemd."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys

import cyclopts

from dooservice_agent.constants import DEFAULT_CONFIG_PATH, TEMPLATES_DIR
from dooservice_models import DEFAULT_DATA_DIR

from ...config import AgentConfig
from ...updates import UpdaterPaths
from ..errors import ExitCode
from ..output import output
from .constants import (
    DEFAULT_GITD_SOCKET,
    GITD_CONFIG,
    GITD_NAME,
    SERVICE_NAME,
    SERVICE_USER,
    SYSTEMD_DIR,
    UNIT_PATH,
    UNIT_TEMPLATE,
    UPDATER_NAME,
    UPDATER_UNITS,
)

app = cyclopts.App(name="agent", help="Manage the dooservice-agent daemon via systemd")


class SystemdCommands:
    """The agent's systemd units."""

    @staticmethod
    @app.command
    def install(*, config: Path = DEFAULT_CONFIG_PATH) -> None:
        """Install the systemd unit file and reload the daemon.

        Args:
            config: Path to the agent.toml config file passed to `serve --config`.
        """
        binary = shutil.which("dooservice-agent")
        if not binary:
            output.error("'dooservice-agent' not found in PATH.")
            sys.exit(ExitCode.GENERAL_ERROR)

        unit_content = UNIT_TEMPLATE.read_text().format(
            exec_start=binary,
            config_path=config,
        )
        try:
            UNIT_PATH.write_text(unit_content)
        except PermissionError:
            output.error(f"Permission denied writing to {UNIT_PATH}. Run as root.")
            sys.exit(ExitCode.GENERAL_ERROR)

        for unit in UPDATER_UNITS:
            content = (
                (TEMPLATES_DIR / unit)
                .read_text()
                .format(
                    exec_start=binary,
                    config_path=config,
                    request_file=UpdaterPaths.REQUEST_FILE,
                )
            )
            (SYSTEMD_DIR / unit).write_text(content)
        UpdaterPaths.REQUEST_DIR.mkdir(parents=True, exist_ok=True)
        try:
            shutil.chown(UpdaterPaths.REQUEST_DIR, user=SERVICE_USER, group=SERVICE_USER)
        except LookupError:
            output.warn(f"No '{SERVICE_USER}' user here; the panel's update requests will not reach the updater.")
        SystemdCommands.install_gitd(config)

        subprocess.run(["systemctl", "daemon-reload"], check=True)
        subprocess.run(["systemctl", "enable", "--now", f"{UPDATER_NAME}.timer", f"{UPDATER_NAME}.path"], check=True)
        output.success(f"Service '{SERVICE_NAME}' installed at {UNIT_PATH}, with its hourly updater.")
        output.info("  Run 'dooservice-agent agent enable' to start on boot.")
        output.info("  Run 'dooservice-agent agent start' to start now.")

    @staticmethod
    def install_gitd(config: Path) -> None:
        """gitd's unit and configuration, rooted where this agent keeps its projects.

        The binary is the updater's to install, from the signed manifest; until it is there
        the unit is written and left alone. Its directories are created here, owned by the
        agent's user, because the service may write nowhere else and cannot create them.
        """
        sdk = AgentConfig.load(config).sdk if config.exists() else None
        data_dir = sdk.data_dir if sdk else DEFAULT_DATA_DIR
        socket = sdk.gitd_socket if sdk else DEFAULT_GITD_SOCKET
        GITD_CONFIG.parent.mkdir(parents=True, exist_ok=True)
        # The socket is always written, where this agent calls gitd: gitd's own default is
        # not dooservice's.
        GITD_CONFIG.write_text(
            f'socket = "{socket}"\nstate = "{data_dir / "gitd"}"\nroots = ["{data_dir / "projects"}"]\n'
        )
        for directory in (data_dir / "gitd", data_dir / "projects"):
            directory.mkdir(parents=True, exist_ok=True)
            try:
                shutil.chown(directory, user=SERVICE_USER, group=SERVICE_USER)
            except LookupError:
                output.warn(f"No '{SERVICE_USER}' user here; gitd will not be able to write in {directory}.")
        unit = (TEMPLATES_DIR / f"{GITD_NAME}.service").read_text().format(gitd_config=GITD_CONFIG, data_dir=data_dir)
        (SYSTEMD_DIR / f"{GITD_NAME}.service").write_text(unit)

    @staticmethod
    @app.command
    def start() -> None:
        """Start the systemd service."""
        subprocess.run(["systemctl", "start", SERVICE_NAME], check=True)
        output.success(f"Service '{SERVICE_NAME}' started.")

    @staticmethod
    @app.command
    def stop() -> None:
        """Stop the systemd service."""
        subprocess.run(["systemctl", "stop", SERVICE_NAME], check=True)
        output.success(f"Service '{SERVICE_NAME}' stopped.")

    @staticmethod
    @app.command
    def restart() -> None:
        """Restart the systemd service."""
        subprocess.run(["systemctl", "restart", SERVICE_NAME], check=True)
        output.success(f"Service '{SERVICE_NAME}' restarted.")

    @staticmethod
    @app.command
    def status() -> None:
        """Show the systemd service status."""
        result = subprocess.run(["systemctl", "status", SERVICE_NAME])
        sys.exit(result.returncode)

    @staticmethod
    @app.command
    def enable() -> None:
        """Enable the service to start automatically on boot."""
        subprocess.run(["systemctl", "enable", SERVICE_NAME], check=True)
        output.success(f"Service '{SERVICE_NAME}' enabled for automatic start.")

    @staticmethod
    @app.command
    def disable() -> None:
        """Disable automatic start on boot."""
        subprocess.run(["systemctl", "disable", SERVICE_NAME], check=True)
        output.success(f"Service '{SERVICE_NAME}' disabled.")

    @staticmethod
    @app.command
    def logs(*, follow: bool = True, lines: int = 100) -> None:
        """Stream service logs via journalctl.

        Args:
            follow: Follow log output in real time.
            lines:  Number of prior lines to show.
        """
        cmd = ["journalctl", "-u", SERVICE_NAME, f"-n{lines}"]
        if follow:
            cmd.append("-f")
        result = subprocess.run(cmd)
        sys.exit(result.returncode)
