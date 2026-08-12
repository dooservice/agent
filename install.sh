#!/usr/bin/env bash
#
# dooservice agent installer.
#
# From the dashboard, one line:
#
#   curl -fsSL https://get.dooservice.sh/install.sh | sudo bash -s -- \
#     --token <token> --orchestrator https://api.dooservice.sh
#
# It claims the server first, so a spent or mistyped token costs seconds rather
# than a filled-in questionnaire. Then it asks only for what is genuinely yours
# to decide — the domain your instances answer on, and where certificates come
# from. Everything else is detected, issued, or sized from the machine.
#
# With no arguments it asks for everything. With every flag it asks for nothing.

set -euo pipefail

# ══════════════════════════════════════════════════════════════════════════════
# Settings
# ══════════════════════════════════════════════════════════════════════════════
BINARY_NAME="dooservice-agent"
INSTALL_DIR="/usr/local/bin"
DATA_DIR="/var/lib/dooservice"
CONFIG_PATH="${DATA_DIR}/agent.toml"
SERVICE_USER="dooservice"
SERVICE_UID=1500

# Where releases live. Every version stays at its own path, and `latest` moves —
# so an install can be pinned by passing --agent-version, and a machine rebuilt a
# year from now gets the same binary it had.
RELEASES_URL="${DOOSERVICE_RELEASES_URL:-https://get.dooservice.sh}"
AGENT_VERSION="${DOOSERVICE_AGENT_VERSION:-latest}"

# ══════════════════════════════════════════════════════════════════════════════
# Output
# ══════════════════════════════════════════════════════════════════════════════
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
CYAN='\033[0;36m'; BOLD='\033[1m'; RESET='\033[0m'

info()    { echo -e "${CYAN}${BOLD}→${RESET} $*"; }
success() { echo -e "${GREEN}${BOLD}✓${RESET} $*"; }
warn()    { echo -e "${YELLOW}${BOLD}!${RESET} $*"; }
error()   { echo -e "\n${RED}${BOLD}✗${RESET} $*\n" >&2; exit 1; }
step()    { echo -e "\n${BOLD}── $* ──${RESET}"; }

# Read from the terminal, not stdin: the whole script arrives on stdin when it is
# piped from curl, so a plain `read` would swallow the rest of itself.
ask() {
    local prompt="$1" var="$2" default="${3:-}" value
    read -rp "$(echo -e "${CYAN}${prompt}${default:+ [${default}]}: ${RESET}")" value </dev/tty
    printf -v "$var" '%s' "${value:-$default}"
}

ask_secret() {
    local prompt="$1" var="$2" value
    read -rsp "$(echo -e "${CYAN}${prompt}: ${RESET}")" value </dev/tty; echo
    printf -v "$var" '%s' "$value"
}

confirm() {
    local answer
    read -rp "$(echo -e "${CYAN}$1 [y/N]: ${RESET}")" answer </dev/tty
    [[ "${answer,,}" == y || "${answer,,}" == yes ]]
}

# ══════════════════════════════════════════════════════════════════════════════
# Arguments
# ══════════════════════════════════════════════════════════════════════════════
TOKEN=""; ORCHESTRATOR_URL=""; NATS_URL=""; AGENT_ID=""; REGION=""
BASE_DOMAIN=""; SERVER_IP=""; ACME_EMAIL=""; DNS_PROVIDER=""; S3_ENDPOINT=""

# A pool machine belongs to the platform and is configured here, in the file, because
# no dashboard offers its settings: it hosts several organizations at once, and one of
# them changing its proxy would be changing it for the rest. A server an organization
# brought is configured from the dashboard afterwards, so this asks it nothing.
POOL=false

usage() {
    cat <<USAGE
Usage: install.sh [options]

  --token TOKEN        Enrollment token, issued in the dashboard
  --orchestrator URL   e.g. https://api.dooservice.sh
  --nats URL           e.g. nats://nats.dooservice.sh:4222
  --name NAME          This server's name in the dashboard (default: hostname)
  --region REGION      e.g. eu-west
  --domain DOMAIN      Base domain for the instances on this server
  --ip ADDRESS         Public IP (default: detected)
  --acme-email EMAIL   Where Let's Encrypt sends expiry notices
  --dns-provider NAME  cloudflare_token | cloudflare_global_key | route53 |
                       digitalocean | hetzner | linode | godaddy | namecheap
                       Omit for HTTP-01, which needs no DNS credentials.
  --s3-endpoint URL    Off-site backups. Omit to keep them on local disk.
  --agent-version V    Install a specific version instead of the latest
  --pool               A machine the platform runs. Asks for the domain, DNS and S3
                       here, because a pool server has no dashboard to set them in.
                       Without it, the server is configured from the dashboard once
                       it is claimed.

Anything omitted is asked for.
USAGE
}

while [ $# -gt 0 ]; do
    case "$1" in
        --token)        TOKEN="$2";            shift 2 ;;
        --orchestrator) ORCHESTRATOR_URL="$2"; shift 2 ;;
        --nats)         NATS_URL="$2";         shift 2 ;;
        --name)         AGENT_ID="$2";         shift 2 ;;
        --region)       REGION="$2";           shift 2 ;;
        --domain)       BASE_DOMAIN="$2";      shift 2 ;;
        --ip)           SERVER_IP="$2";        shift 2 ;;
        --acme-email)   ACME_EMAIL="$2";       shift 2 ;;
        --dns-provider) DNS_PROVIDER="$2";     shift 2 ;;
        --s3-endpoint)  S3_ENDPOINT="$2";      shift 2 ;;
        --agent-version) AGENT_VERSION="$2";    shift 2 ;;
        --pool)         POOL=true;             shift ;;
        --help|-h)      usage; exit 0 ;;
        *)              echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
    esac
done

# ══════════════════════════════════════════════════════════════════════════════
# Header
# ══════════════════════════════════════════════════════════════════════════════
print_header() {
    echo -e "${BOLD}"
    echo "  ██████╗  ██████╗  ██████╗ ███████╗███████╗██████╗ ██╗   ██╗██╗ ██████╗███████╗"
    echo "  ██╔══██╗██╔═══██╗██╔═══██╗██╔════╝██╔════╝██╔══██╗██║   ██║██║██╔════╝██╔════╝"
    echo "  ██║  ██║██║   ██║██║   ██║███████╗█████╗  ██████╔╝██║   ██║██║██║     █████╗  "
    echo "  ██║  ██║██║   ██║██║   ██║╚════██║██╔══╝  ██╔══██╗╚██╗ ██╔╝██║██║     ██╔══╝  "
    echo "  ██████╔╝╚██████╔╝╚██████╔╝███████║███████╗██║  ██║ ╚████╔╝ ██║╚██████╗███████╗"
    echo "  ╚═════╝  ╚═════╝  ╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝  ╚═══╝  ╚═╝ ╚═════╝╚══════╝"
    echo -e "${RESET}"
    echo -e "  ${BOLD}Agent Installer${RESET}\n"
}

# ══════════════════════════════════════════════════════════════════════════════
# 1 — Is this machine suitable
# ══════════════════════════════════════════════════════════════════════════════
preflight() {
    step "Checking this machine"
    [[ $EUID -eq 0 ]]          || error "Run as root: sudo bash install.sh"
    command -v curl >/dev/null || error "curl is required"
    grep -qi ubuntu /etc/os-release 2>/dev/null || error "Ubuntu is required"

    CPU_CORES=$(nproc)
    TOTAL_RAM_GB=$(( $(awk '/MemTotal/ {print $2}' /proc/meminfo) / 1024 / 1024 ))
    [ "${TOTAL_RAM_GB}" -lt 2 ] && warn "Only ${TOTAL_RAM_GB} GB RAM — Odoo will be tight"
    success "Ubuntu · ${CPU_CORES} cores · ${TOTAL_RAM_GB} GB RAM"
}

# ══════════════════════════════════════════════════════════════════════════════
# 2 — Docker
# ══════════════════════════════════════════════════════════════════════════════
install_docker() {
    step "Docker"
    if command -v docker >/dev/null; then
        success "Already installed"
        return
    fi

    info "Installing from Docker's own repository..."
    install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
    cat > /etc/apt/sources.list.d/docker.sources <<SOURCES
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "$VERSION_CODENAME")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
SOURCES
    apt-get update -qq
    apt-get install -y -qq docker-ce docker-ce-cli containerd.io \
        docker-buildx-plugin docker-compose-plugin
    systemctl enable --now docker
    success "Installed"
}

# ══════════════════════════════════════════════════════════════════════════════
# 3 — The agent
# ══════════════════════════════════════════════════════════════════════════════
install_binary() {
    step "Agent"
    local staged="/tmp/${BINARY_NAME}.staged"
    local url="${RELEASES_URL}/agent/${AGENT_VERSION}/${BINARY_NAME}"

    info "Downloading ${AGENT_VERSION}..."
    curl -fsSL --retry 3 "${url}" -o "${staged}" \
        || error "Could not download the agent from ${url}"

    # A truncated download installs happily and dies later with an error that
    # says nothing about downloading. Prove it runs before replacing anything.
    chmod +x "${staged}"
    "${staged}" --version >/dev/null 2>&1 \
        || error "That download is not a working agent — it arrived incomplete. Try again."

    install -m 755 "${staged}" "${INSTALL_DIR}/${BINARY_NAME}"
    rm -f "${staged}"
    success "$("${INSTALL_DIR}/${BINARY_NAME}" --version)"
}

# ══════════════════════════════════════════════════════════════════════════════
# 4 — System user
# ══════════════════════════════════════════════════════════════════════════════
setup_system() {
    step "System user"
    if id "${SERVICE_USER}" >/dev/null 2>&1; then
        success "'${SERVICE_USER}' already exists"
    else
        useradd --uid "${SERVICE_UID}" --home-dir "${DATA_DIR}" \
            --shell /usr/sbin/nologin "${SERVICE_USER}"
        success "Created '${SERVICE_USER}'"
    fi
    # Every time, not only on creation: an older install may predate the group.
    usermod -aG docker "${SERVICE_USER}"

    mkdir -p "${DATA_DIR}"
    chown "${SERVICE_USER}:${SERVICE_USER}" "${DATA_DIR}"
    success "${DATA_DIR}"
}

# ══════════════════════════════════════════════════════════════════════════════
# 5 — Claim the server
# ══════════════════════════════════════════════════════════════════════════════
# Before anything is configured, on purpose. The token is single use and expires
# in a day, so learning it is spent should be cheap. Everything after this runs
# on a server that already has an identity to connect with.
enrol() {
    step "Claiming this server"

    [ -n "${ORCHESTRATOR_URL}" ] || ask "Orchestrator URL" ORCHESTRATOR_URL "https://api.dooservice.sh"
    [ -n "${TOKEN}" ]            || ask "Enrollment token" TOKEN
    [ -n "${TOKEN}" ]            || error "A token is required. Issue one in the dashboard, under your organization."

    AGENT_ID="${AGENT_ID:-$(hostname)}"

    "${INSTALL_DIR}/${BINARY_NAME}" enroll \
        --token "${TOKEN}" --orchestrator "${ORCHESTRATOR_URL}" \
        || error "Enrollment failed. Issue a fresh token, then run:
    ${BINARY_NAME} enroll --token <token> --orchestrator ${ORCHESTRATOR_URL}"

}

# ══════════════════════════════════════════════════════════════════════════════
# 6 — What is yours to decide
# ══════════════════════════════════════════════════════════════════════════════
collect_settings() {
    step "Connection"
    [ -n "${NATS_URL}" ] || ask "NATS URL" NATS_URL "nats://nats.dooservice.sh:4222"
    [ -n "${REGION}" ]   || ask "Region" REGION "eu-west"

    # The domain is asked here rather than left to the dashboard: it is a property of
    # the machine, like its address, and the proxy cannot come up without one — an
    # install that ends with nothing serving is not an install.
    step "Your domain"
    info "Instances on this server answer on subdomains of it."
    [ -n "${BASE_DOMAIN}" ] || ask "Base domain (e.g. clientes.example.com)" BASE_DOMAIN

    if [ -z "${SERVER_IP}" ]; then
        local detected
        detected="$(curl -fsS --max-time 5 https://api.ipify.org 2>/dev/null || true)"
        ask "Public IP" SERVER_IP "${detected}"
    fi
    [ -n "${ACME_EMAIL}" ] || ask "Email for certificate notices" ACME_EMAIL

    # DNS belongs here with the domain, for the same reason: the proxy asks for
    # certificates as soon as it starts, and on a server whose records it cannot
    # create, the first thing anyone sees is a certificate that will not issue.
    collect_dns

    # Backups are the exception. Nothing depends on them at boot, and where they go
    # is a decision about storage the organization owns — so on a server they own,
    # it waits for the dashboard. A pool machine has no dashboard offering it: it
    # hosts several organizations, and one of them changing this would change it for
    # the rest.
    if [ "${POOL}" != true ]; then
        info "Backups are set from the dashboard once this server is claimed."
        return 0
    fi

    collect_s3
}

# TLS works without any of this: HTTP-01 only needs the domain pointing here. A
# DNS provider buys wildcard certificates and records created for you, and is the
# only reason to hand over an API token.
collect_dns() {
    if [ -z "${DNS_PROVIDER}" ]; then
        echo
        info "A DNS provider lets the agent create records and issue wildcard certificates."
        info "Without one it uses HTTP-01, which needs no credentials."
        confirm "Configure a DNS provider?" || return 0
        ask "Provider" DNS_PROVIDER "cloudflare_token"
    fi

    case "${DNS_PROVIDER}" in
        cloudflare_token)      ask_secret "Cloudflare API token" CF_TOKEN ;;
        cloudflare_global_key) ask "Cloudflare email" CF_EMAIL
                               ask_secret "Cloudflare global key" CF_GLOBAL_KEY ;;
        route53)               ask "Access key ID" R53_KEY
                               ask_secret "Secret access key" R53_SECRET
                               ask "Region" R53_REGION "us-east-1" ;;
        digitalocean)          ask_secret "DigitalOcean API token" DO_TOKEN ;;
        hetzner)               ask_secret "Hetzner API key" HZ_KEY ;;
        linode)                ask_secret "Linode token" LN_TOKEN ;;
        godaddy)               ask "GoDaddy API key" GD_KEY
                               ask_secret "GoDaddy API secret" GD_SECRET ;;
        namecheap)             ask "Namecheap API user" NC_USER
                               ask_secret "Namecheap API key" NC_KEY ;;
        "")                    ;;
        *)                     error "Unknown DNS provider: ${DNS_PROVIDER}" ;;
    esac
}

collect_s3() {
    if [ -z "${S3_ENDPOINT}" ]; then
        echo
        info "Backups stay on this server's disk unless you point them at S3."
        confirm "Send backups off-site?" || return 0
        ask "S3 endpoint (e.g. https://s3.amazonaws.com)" S3_ENDPOINT
    fi

    [ -n "${S3_ENDPOINT}" ] || return 0
    ask_secret "Access key" S3_KEY
    ask_secret "Secret key" S3_SECRET
    ask "Bucket" S3_BUCKET "dooservice-backups"
    ask "Region" S3_REGION "us-east-1"
}

# ══════════════════════════════════════════════════════════════════════════════
# 7 — Configuration
# ══════════════════════════════════════════════════════════════════════════════
# Postgres and PgDog are sized from this machine. Defaults that suit a 64 GB
# server will not start on a 2 GB one, and the reverse wastes what was paid for.
write_config() {
    step "Configuration"

    local shared_buffers=$(( TOTAL_RAM_GB * 1024 / 4 ))
    local effective_cache=$(( TOTAL_RAM_GB * 1024 * 3 / 4 ))
    local maintenance_mem=$(( TOTAL_RAM_GB * 1024 / 16 ))
    local max_connections=$(( CPU_CORES * 25 ))
    local pgdog_workers=$(( CPU_CORES > 4 ? 4 : CPU_CORES ))
    [ "${shared_buffers}" -lt 128 ] && shared_buffers=128
    [ "${maintenance_mem}" -lt 64 ]  && maintenance_mem=64
    [ "${max_connections}" -lt 100 ] && max_connections=100

    local wildcard=false
    [ -n "${DNS_PROVIDER}" ] && wildcard=true

    # A pool machine takes work from its region's shared queue; a server an
    # organization brought hears only what is addressed to it.
    local dedicated=true
    [ "${POOL}" = true ] && dedicated=false

    # Private from the moment it exists: it carries a database password and, if you
    # gave one, a DNS token.
    umask 077
    cat > "${CONFIG_PATH}" <<TOML
# dooservice agent — written by the installer on $(date -u +"%Y-%m-%dT%H:%M:%SZ")
# ${CPU_CORES} cores, ${TOTAL_RAM_GB} GB RAM

nats_url = "${NATS_URL}"
region   = "${REGION}"
agent_id = "${AGENT_ID}"

# Where this agent reaches the orchestrator over HTTP: it claimed the server
# through here, and asks here again if its NATS credentials ever lapse.
orchestrator_url = "${ORCHESTRATOR_URL}"

# This server belongs to an organization, so it takes only the work addressed to
# it — never the shared queue carrying other tenants' jobs.
dedicated = ${dedicated}

heartbeat_interval     = 30
max_concurrent_backups = 3

[sdk]
data_dir = "${DATA_DIR}"
debug    = false

[sdk.postgres]
superuser_password           = "$(openssl rand -hex 32)"
max_connections              = ${max_connections}
shared_buffers               = "${shared_buffers}MB"
effective_cache_size         = "${effective_cache}MB"
maintenance_work_mem         = "${maintenance_mem}MB"
work_mem                     = "8MB"
random_page_cost             = "1.1"
effective_io_concurrency     = 200
wal_compression              = "on"
checkpoint_completion_target = "0.9"

[sdk.pgdog]
workers           = ${pgdog_workers}
pooler_mode       = "session"
default_pool_size = 10

[sdk.proxy]
base_domain       = "${BASE_DOMAIN}"
secondary_domains = []
server_ip         = "${SERVER_IP}"
acme_email        = "${ACME_EMAIL}"
dns_provider      = "${DNS_PROVIDER}"
acme_staging      = false
acme_use_wildcard = ${wildcard}

[sdk.dns]
cloudflare_api_token      = "${CF_TOKEN:-}"
cloudflare_email          = "${CF_EMAIL:-}"
cloudflare_global_key     = "${CF_GLOBAL_KEY:-}"
route53_access_key_id     = "${R53_KEY:-}"
route53_secret_access_key = "${R53_SECRET:-}"
route53_region            = "${R53_REGION:-}"
digitalocean_api_token    = "${DO_TOKEN:-}"
hetzner_api_key           = "${HZ_KEY:-}"
linode_token              = "${LN_TOKEN:-}"
godaddy_api_key           = "${GD_KEY:-}"
godaddy_api_secret        = "${GD_SECRET:-}"
namecheap_api_user        = "${NC_USER:-}"
namecheap_api_key         = "${NC_KEY:-}"

[sdk.s3]
endpoint   = "${S3_ENDPOINT:-}"
access_key = "${S3_KEY:-}"
secret_key = "${S3_SECRET:-}"
bucket     = "${S3_BUCKET:-dooservice-backups}"
region     = "${S3_REGION:-us-east-1}"
TOML
    umask 022

    chown "${SERVICE_USER}:${SERVICE_USER}" "${CONFIG_PATH}"
    success "${CONFIG_PATH}"
}

# ══════════════════════════════════════════════════════════════════════════════
# 8 — Bring it up
# ══════════════════════════════════════════════════════════════════════════════
install_service() {
    step "Service"
    "${INSTALL_DIR}/${BINARY_NAME}" agent install --config "${CONFIG_PATH}"
    systemctl enable "${BINARY_NAME}" >/dev/null 2>&1
    success "Installed and enabled at boot"
}

bootstrap_infrastructure() {
    step "Infrastructure"
    "${INSTALL_DIR}/${BINARY_NAME}" bootstrap configure
    info "Starting Postgres, PgDog and Traefik..."
    "${INSTALL_DIR}/${BINARY_NAME}" bootstrap start
    success "Running"
}

# Everything up to here ran as root, and everything it wrote into ${DATA_DIR} —
# credentials, the agent's database — is owned by root. The daemon runs as
# ${SERVICE_USER}, which could read all of it and write none of it: an agent that
# starts, connects, and fails the first time it is asked to remember anything.
hand_over_data() {
    chown -R "${SERVICE_USER}:${SERVICE_USER}" "${DATA_DIR}"
}

start_agent() {
    step "Agent"
    systemctl restart "${BINARY_NAME}"

    for _ in $(seq 1 10); do
        systemctl is-active --quiet "${BINARY_NAME}" && break
        sleep 1
    done

    # Saying "complete" over a service that is not running is how an install gets
    # reported as done and rediscovered as broken a week later.
    systemctl is-active --quiet "${BINARY_NAME}" || error "The agent did not start. It said:
    journalctl -u ${BINARY_NAME} -n 50 --no-pager"
    success "Connected"
}

summary() {
    echo
    echo -e "${GREEN}${BOLD}Done.${RESET} This server is claimed and connected."
    echo
    echo "  In the dashboard      ${AGENT_ID}"
    echo "  Instances answer on   *.${BASE_DOMAIN}"
    echo
    echo "  Logs     journalctl -u ${BINARY_NAME} -f"
    echo "  Status   ${BINARY_NAME} agent status"
    echo "  Config   ${CONFIG_PATH}"
    echo
}

main() {
    print_header
    preflight
    install_docker
    install_binary
    setup_system
    enrol
    collect_settings
    write_config
    install_service
    bootstrap_infrastructure
    hand_over_data
    start_agent
    summary
}

main
