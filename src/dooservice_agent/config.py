from __future__ import annotations

import logging
import os
from pathlib import Path
import shutil
import socket

import msgspec
import tomlkit

from dooservice_models import DEFAULT_DATA_DIR
from dooservice_sdk import Config

TEMPLATES_DIR      = Path(__file__).parent / "templates"
DEFAULT_CONFIG_PATH = DEFAULT_DATA_DIR / "agent.toml"
DEFAULT_RELEASES_URL = "https://get.dooservice.sh"

log = logging.getLogger(__name__)


def resolve_agent_id() -> str:
    return socket.gethostname()


class AgentConfig(msgspec.Struct, frozen=True):
    nats_url:               str = ""
    region:                 str = ""
    heartbeat_interval:     int = 30
    max_concurrent_backups: int = 3
    agent_id:               str = ""
    orchestrator_url:       str = ""
    #: Optional. Detected on each start when empty — see `network.resolve_server_ip`.
    #: The one thing about this machine the orchestrator cannot work out for itself,
    #: and what every DNS record it creates for this server points at.
    server_ip:              str = ""
    #: Where the signed release manifest and the binaries are downloaded from.
    releases_url:           str = DEFAULT_RELEASES_URL
    sdk: Config = msgspec.field(default_factory=Config)

    def resolve_agent_id(self) -> str:
        return self.agent_id or resolve_agent_id()

    @classmethod
    def from_toml(cls, path: Path) -> AgentConfig:
        with open(path) as file:
            data = tomlkit.load(file).unwrap()
        if "updates" in data:
            log.warning("[updates] in %s is no longer read; the update hours are set from the panel", path)
        return cls(
            nats_url=data.get("nats_url", ""),
            region=data.get("region", ""),
            heartbeat_interval=data.get("heartbeat_interval", 30),
            max_concurrent_backups=data.get("max_concurrent_backups", 3),
            agent_id=data.get("agent_id", ""),
            orchestrator_url=data.get("orchestrator_url", ""),
            server_ip=data.get("server_ip", ""),
            releases_url=data.get("releases_url", DEFAULT_RELEASES_URL),
            sdk=Config.from_dict(data.get("sdk", {})),
        )

    @classmethod
    def load(cls, config_path: Path | None = None) -> AgentConfig:
        if config_path is not None:
            return cls.from_toml(config_path)
        env_override = os.environ.get("DOOSERVICE_AGENT_CONFIG")
        if env_override:
            return cls.from_toml(Path(env_override))
        if DEFAULT_CONFIG_PATH.exists():
            return cls.from_toml(DEFAULT_CONFIG_PATH)
        return cls.create_default()

    @classmethod
    def create_default(cls) -> AgentConfig:
        DEFAULT_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(TEMPLATES_DIR / "agent.toml", DEFAULT_CONFIG_PATH)
        return cls.from_toml(DEFAULT_CONFIG_PATH)
