from __future__ import annotations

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


def resolve_agent_id() -> str:
    return socket.gethostname()


class AgentConfig(msgspec.Struct, frozen=True):
    nats_url:               str = ""
    nats_user:              str = "agent"
    nats_password:          str = ""
    region:                 str = ""
    heartbeat_interval:     int = 30
    max_concurrent_backups: int = 3
    # Identifies this server in the orchestrator's registry. Empty means the OS
    # hostname, which is fine for servers this platform runs, but two customers can
    # easily both own an "ubuntu-server" — set it explicitly on a self-hosted agent.
    agent_id:               str = ""
    # Only needed to enroll: the HTTP address of the orchestrator, and the one-time
    # token the owning organization issued in the dashboard.
    orchestrator_url:       str = ""
    enrollment_token:       str = ""
    # True on a server the customer owns. Such an agent takes only the work addressed
    # to it: the region inbox is a queue shared by every agent in that region, so
    # joining it would mean consuming other tenants' jobs. Under operator mode its
    # credentials deny that subject outright — this flag keeps the agent from asking
    # for something it will be refused, and must agree with what the orchestrator
    # issued.
    dedicated:              bool = False
    sdk: Config = msgspec.field(default_factory=Config)

    def resolve_agent_id(self) -> str:
        return self.agent_id or resolve_agent_id()

    @classmethod
    def from_toml(cls, path: Path) -> AgentConfig:
        with open(path) as file:
            data = tomlkit.load(file).unwrap()
        return cls(
            nats_url=data.get("nats_url", ""),
            nats_user=data.get("nats_user", "agent"),
            nats_password=data.get("nats_password", ""),
            region=data.get("region", ""),
            heartbeat_interval=data.get("heartbeat_interval", 30),
            max_concurrent_backups=data.get("max_concurrent_backups", 3),
            agent_id=data.get("agent_id", ""),
            orchestrator_url=data.get("orchestrator_url", ""),
            enrollment_token=data.get("enrollment_token", ""),
            dedicated=data.get("dedicated", False),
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
