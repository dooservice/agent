"""Where the agent keeps its files, and how it enrols, renews its credential and finds its address."""

from __future__ import annotations

from pathlib import Path

from dooservice_models import DEFAULT_DATA_DIR

TEMPLATES_DIR = Path(__file__).parent / "templates"
DEFAULT_CONFIG_PATH = DEFAULT_DATA_DIR / "agent.toml"
DEFAULT_RELEASES_URL = "https://get.dooservice.sh"

RENEW_PATH = "/api/v2/agents/credentials/renew"
RENEW_TIMEOUT_SECONDS = 30
RENEW_WITHIN_SECONDS = 24 * 3600
RENEW_CHECK_SECONDS = 3600
#: How long the address the orchestrator gave is tried before the configured one.
TOLD_URL_CONNECT_SECONDS = 20

ENROLL_PATH = "/api/v2/agents/enroll"
ENROLL_TIMEOUT_SECONDS = 30
STATE_FILENAME = "enrollment.json"
PROXY_FILENAME = "proxy.json"
CREDS_FILENAME = "nats.creds"
SEED_FILENAME = "nats.seed"
NATS_URL_FILENAME = "nats.url"

PUBLIC_IP_SERVICES = ("https://api.ipify.org", "https://ifconfig.me/ip")
DETECT_TIMEOUT_SECONDS = 5
