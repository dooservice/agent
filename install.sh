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
POSTGRES_IMAGE="ghcr.io/dooservice/dooservice-postgres:16"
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
#
# A machine that has just been created has no terminal at all — the installer runs
# from cloud-init, before anybody logs in — so there is nobody to ask: the default
# stands, and a question without one is a missing option rather than a prompt into
# the void. Opening the terminal is the test, not looking at it: the device file is
# there on a machine nobody is logged into, and only opening it fails.
ask() {
    local prompt="$1" var="$2" default="${3:-}" value
    if ! : 2>/dev/null </dev/tty; then
        [ -n "${default}" ] || error "No terminal to ask for ${prompt}. Pass it as an option."
        printf -v "$var" '%s' "${default}"
        return
    fi
    read -rp "$(echo -e "${CYAN}${prompt}${default:+ [${default}]}: ${RESET}")" value </dev/tty
    printf -v "$var" '%s' "${value:-$default}"
}

# ══════════════════════════════════════════════════════════════════════════════
# Arguments
# ══════════════════════════════════════════════════════════════════════════════
TOKEN=""; ORCHESTRATOR_URL=""; NATS_URL=""; AGENT_ID=""; REGION=""
SERVER_IP=""; PRIVATE=""; UNINSTALL=""; PURGE=""

usage() {
    cat <<USAGE
Usage: install.sh [options]

  --token TOKEN        Enrollment token, issued in the dashboard
  --orchestrator URL   e.g. https://api.dooservice.sh
  --nats URL           e.g. nats://nats.dooservice.sh:4222
  --name NAME          This server's name in the dashboard (default: hostname)
  --region REGION      e.g. eu-west
  --ip ADDRESS         The address its instances answer on (default: detected)
  --private            This server lives on a private network: its address is the one
                       it has on that network, not the public one, and its instances
                       are reachable from there and nowhere else
  --agent-version V    Install a specific version instead of the latest
  --uninstall          Remove the agent from this machine: the service, the binary and
                       the shared containers. The instances and their databases stay.
  --purge              With --uninstall, also delete the data: every instance, its
                       database and its backups on this machine. There is no undo.

Anything omitted is asked for. The domain this server serves is not asked for at
all: the orchestrator owns it and hands it over when the server is claimed.
USAGE
}

while [ $# -gt 0 ]; do
    case "$1" in
        --token)        TOKEN="$2";            shift 2 ;;
        --orchestrator) ORCHESTRATOR_URL="$2"; shift 2 ;;
        --nats)         NATS_URL="$2";         shift 2 ;;
        --name)         AGENT_ID="$2";         shift 2 ;;
        --region)       REGION="$2";           shift 2 ;;
        --ip)           SERVER_IP="$2";        shift 2 ;;
        --private)      PRIVATE="1";           shift 1 ;;
        --agent-version) AGENT_VERSION="$2";    shift 2 ;;
        --uninstall)    UNINSTALL="1";         shift 1 ;;
        --purge)        PURGE="1";             shift 1 ;;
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
    command -v git  >/dev/null || apt-get install -y -qq git || error "git is required"
    grep -qi ubuntu /etc/os-release 2>/dev/null || error "Ubuntu is required. This installer
builds the server with apt, systemd and Docker's own Ubuntu repository, so no other
distribution —and no Windows without WSL— can run it."

    # From 24.04 on, and not as a preference: the agent is a single binary built on
    # 24.04, so an older Ubuntu has older system libraries than the ones it was linked
    # against and it does not start at all. Above 26.04 is untested rather than
    # impossible, so that one only warns.
    UBUNTU_VERSION="$(. /etc/os-release && echo "${VERSION_ID}")"
    UBUNTU_NUMBER="${UBUNTU_VERSION//./}"
    if [ "${UBUNTU_NUMBER}" -lt 2404 ] 2>/dev/null; then
        error "Ubuntu ${UBUNTU_VERSION} is too old. The agent needs 24.04 or newer:
it is one binary, built on 24.04, and an older release carries older system libraries
than the ones it was linked against — it would not even start.

Supported: Ubuntu 24.04 to 26.04."
    fi
    if [ "${UBUNTU_NUMBER}" -gt 2604 ] 2>/dev/null; then
        warn "Ubuntu ${UBUNTU_VERSION} is newer than the tested releases (24.04 to 26.04)"
    fi

    # Whether anything already answers on the ports this server needs. A connection
    # rather than a look at the listeners: on WSL with mirrored networking the thing
    # holding the port lives on the Windows side -a web filter like FortiClient, IIS,
    # whatever- and does not show up in this machine's socket table at all.
    # Unless it is us: a server being reinstalled or updated has its own proxy up, and
    # refusing to reinstall because the machine is already working would be absurd.
    ours=""
    if command -v docker >/dev/null && docker ps --format '{{.Names}}' 2>/dev/null | grep -qx dooservice-traefik; then
        ours="1"
    fi

    for port in 80 443; do
        if [ -z "${ours}" ] && timeout 1 bash -c "exec 3<>/dev/tcp/127.0.0.1/${port}" 2>/dev/null; then
            error "Something already answers on port ${port}, and this server needs it.

Traefik listens on 80 and 443 and cannot share them. On Windows with WSL they are the
same ports as Windows': a web filter such as FortiClient, IIS, or any other local
server will be holding them. Stop it -for FortiClient it is enough to turn off its web
filter- and run this again.

On Linux, 'ss -ltnp | grep -E \":(80|443)\"' names what has it."
        fi
    done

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
# WireGuard is how a private server's projects reach the internet: it opens a
# tunnel out to a relay, which needs these tools present. Installed on every
# server rather than only the private ones — it is a few hundred kilobytes, and
# a server that is marked private later would otherwise need this script run
# again to be able to do anything about it.
install_wireguard() {
    step "Tunnelling"

    if command -v wg >/dev/null 2>&1; then
        success "wireguard-tools already installed"
        return
    fi

    export DEBIAN_FRONTEND=noninteractive
    apt-get install -y -qq wireguard-tools >/dev/null 2>&1 \
        && success "wireguard-tools installed" \
        || warn "Could not install wireguard-tools; this server will not be able to expose projects"
}

verify_checksum() {
    local file="$1" sum_url="$2" expected actual
    expected="$(curl -fsSL --retry 3 "${sum_url}" | tr -d '[:space:]')" \
        || { rm -f "${file}"; error "Could not download the checksum from ${sum_url}"; }
    actual="$(sha256sum "${file}" | cut -d' ' -f1)"
    [ -n "${expected}" ] && [ "${expected}" = "${actual}" ] \
        || { rm -f "${file}"; error "The download does not match its checksum. Nothing was installed. Try again."; }
}

normalize_id() {
    printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | sed -e 's/[^a-z0-9-]/-/g' -e 's/--*/-/g' -e 's/^-//' -e 's/-$//' | cut -c1-63 | sed -e 's/-$//'
}

install_binary() {
    step "Agent"
    local staged="/tmp/${BINARY_NAME}.staged"
    local url="${RELEASES_URL}/agent/${AGENT_VERSION}/${BINARY_NAME}"

    info "Downloading ${AGENT_VERSION}..."
    curl -fsSL --retry 3 "${url}" -o "${staged}" \
        || error "Could not download the agent from ${url}"
    verify_checksum "${staged}" "${url}.sha256"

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

    AGENT_ID="$(normalize_id "${AGENT_ID:-$(hostname)}")"
    [ -n "${AGENT_ID}" ] || error "This server needs a name: pass --name with letters, digits and hyphens."

    # The name goes with the token: the claim decides the identity this server is
    # known by, and the credentials issued for it. Leaving it for the config file,
    # written further down, claimed the server under its hostname and then ran it
    # under another name, with credentials that refused every subject.
    "${INSTALL_DIR}/${BINARY_NAME}" enroll \
        --token "${TOKEN}" --orchestrator "${ORCHESTRATOR_URL}" --name "${AGENT_ID}" ${PRIVATE:+--private} \
        || error "Enrollment failed. Issue a fresh token, then run:
    ${BINARY_NAME} enroll --token <token> --orchestrator ${ORCHESTRATOR_URL}"

}

# ══════════════════════════════════════════════════════════════════════════════
# 6 — What is yours to decide
# ══════════════════════════════════════════════════════════════════════════════
# Where this machine is, as a word for the dashboard to show. Taken from its time
# zone, which is the one thing a machine knows about where it stands — and a label
# nobody has to be asked for. Empty is a fine answer: the dashboard says «no region».
# UTC and the Etc zones name no place, only an offset, so they leave it empty.
detect_region() {
    local zone
    zone="$(timedatectl show -p Timezone --value 2>/dev/null || cat /etc/timezone 2>/dev/null || true)"
    case "${zone}" in ""|UTC|Etc/*) return 0 ;; esac
    echo "${zone}" | tr '[:upper:]/' '[:lower:]-'
}

# The address this machine is reached at, which is a different question on each kind
# of server. A public one answers on the address the internet sees; a private one on
# the address it has on its own network, and asking the internet about that gives the
# router the whole office shares — which is exactly the mistake this avoids.
detect_address() {
    if [ -n "${PRIVATE}" ]; then
        ip -4 route get 1.1.1.1 2>/dev/null | awk '{for (i=1; i<NF; i++) if ($i == "src") print $(i+1)}' | head -1
        return
    fi
    curl -fsS --max-time 5 https://api.ipify.org 2>/dev/null || true
}

collect_settings() {
    step "This server"

    # Nothing is asked here any more. Everything on this screen is something the
    # machine or the platform already knows, and every question was one more chance to
    # answer it wrong — the address this server is reached at was asked with the public
    # one filled in, and a laptop that took that default published its instances at its
    # own router.
    NATS_URL="${NATS_URL:-nats://nats.dooservice.sh:4222}"
    REGION="${REGION:-$(detect_region)}"
    SERVER_IP="${SERVER_IP:-$(detect_address)}"

    [ -n "${SERVER_IP}" ] || error "Could not work out this machine's address. Pass it with --ip."

    info "Address     ${SERVER_IP}${PRIVATE:+ (private network)}"
    info "Region      ${REGION:-not set}"
    info "NATS        ${NATS_URL}"

    # The backups are not asked for either: where they are kept belongs to the
    # orchestrator, and the credentials for it never come down here. A server with no
    # orchestrator to ask keeps its backups on its own disk.
    #
    # The domain and the certificate email are not asked for. They belong to the
    # platform, not to this machine: the orchestrator holds one domain for every
    # server, and handed this one its share when the token above was spent.
    #
    # Nor are DNS credentials, which is the point. The orchestrator creates the
    # records with a token that never leaves it, so this server gets certificates
    # over HTTP-01 and has nothing to keep secret but its own database password.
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

    # Private from the moment it exists: it carries a database password. It no
    # longer carries a DNS token — there is none on this machine to carry.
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

# What DNS records for this server point at. The orchestrator creates them; this is
# the one part of the address only this machine can know.
server_ip = "${SERVER_IP}"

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
    # gitd travels with the agent in the signed manifest, and the updater is what puts
    # it in place. Run once now rather than in an hour; without it the agent does its
    # git itself, so a failure here is not one.
    systemctl start --no-block "${BINARY_NAME}-update.service" >/dev/null 2>&1 || true
}

bootstrap_infrastructure() {
    step "Infrastructure"
    "${INSTALL_DIR}/${BINARY_NAME}" bootstrap configure
    info "Starting Postgres, PgDog and Traefik..."

    # Pulling three images is the first thing this machine does over the internet, and
    # the first thing that fails when its network is not what it looks like: a DNS the
    # Docker daemon cannot use, a VPN in the middle, a proxy nobody mentioned. The
    # server is already claimed by now, so this is not a reason to start over — it is
    # a reason to say what broke and where to pick it up.
    if ! "${INSTALL_DIR}/${BINARY_NAME}" bootstrap start; then
        error "Could not start the infrastructure - the line above says what failed.

The two things that go wrong here:

  1. Ports 80 or 443 are taken. Traefik answers on them and cannot share them.
     See who has them:   ss -ltnp | grep -E ':80|:443'
     On Windows with WSL in mirrored mode they are the same ports as Windows',
     so it may be IIS, the World Wide Web Publishing service or another server.

  2. This machine cannot reach the registry. Check it with:
         docker pull ${POSTGRES_IMAGE}
     'no such host' is a Docker daemon without DNS: put
     {\"dns\": [\"1.1.1.1\", \"8.8.8.8\"]} in /etc/docker/daemon.json and
     run systemctl restart docker.

Nothing that is already done gets undone: the agent is installed and this server is
already claimed. Once the cause is gone, finish the installation with:

    ${BINARY_NAME} bootstrap start
    chown -R ${SERVICE_USER}:${SERVICE_USER} ${DATA_DIR}
    systemctl restart ${BINARY_NAME}"
    fi
    success "Running"
}

# Everything up to here ran as root, and everything it wrote into ${DATA_DIR} —
# credentials, the agent's database — is owned by root. The daemon runs as
# ${SERVICE_USER}, which could read all of it and write none of it: an agent that
# starts, connects, and fails the first time it is asked to remember anything.
# Everything under the data directory belongs to the service user, including the
# credentials the enrollment just wrote as root. Run before the shared services and
# again after them: the first call is what leaves a half-finished install able to
# start —a machine that fails to pull an image still has its agent— and the second
# picks up what Postgres, PgDog and Traefik wrote on their way up.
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
    echo "  Runs                  only work its owner sends it"
    echo "  In the dashboard      ${AGENT_ID}"
    echo "  Domain                assigned by the orchestrator"
    echo
    echo "  Logs     journalctl -u ${BINARY_NAME} -f"
    echo "  Status   ${BINARY_NAME} agent status"
    echo "  Config   ${CONFIG_PATH}"
    echo
}

# ══════════════════════════════════════════════════════════════════════════════
# Removal
# ══════════════════════════════════════════════════════════════════════════════

# What the installer left, taken back in the order that keeps the machine working
# while it happens: the daemon first, then what it was running, then itself.
#
# The data is kept unless it is asked for. A server is removed from the platform far
# more often than its databases are meant to be destroyed —a machine that is being
# rebuilt, one that changed hands, one that was registered in the wrong
# organization— and the instances on it are somebody's customers.
uninstall() {
    print_header
    [[ $EUID -eq 0 ]] || error "Run as root: sudo bash install.sh --uninstall"

    step "Stopping the agent"
    systemctl disable --now "${BINARY_NAME}" >/dev/null 2>&1 || true
    rm -f "/etc/systemd/system/${BINARY_NAME}.service"
    systemctl daemon-reload >/dev/null 2>&1 || true
    success "Service removed"

    step "Shared services"
    if [ -x "${INSTALL_DIR}/${BINARY_NAME}" ]; then
        "${INSTALL_DIR}/${BINARY_NAME}" bootstrap destroy >/dev/null 2>&1 || true
    fi
    docker rm -f dooservice-traefik dooservice-postgres-backend dooservice-pgdog >/dev/null 2>&1 || true
    success "Postgres, PgDog and Traefik removed"

    if [ -n "${PURGE}" ]; then
        step "Instances and data"
        warn "Deleting every instance on this machine, with its database and its backups"
        docker ps -aq --filter "name=dooservice-" | xargs -r docker rm -f >/dev/null 2>&1 || true
        docker volume ls -q --filter "name=dooservice-" | xargs -r docker volume rm -f >/dev/null 2>&1 || true
        docker network rm dooservice-shared-network >/dev/null 2>&1 || true
        rm -rf "${DATA_DIR}"
        success "Nothing of this platform is left on this machine"
    else
        info "The instances and their data are still in ${DATA_DIR} — pass --purge to delete them"
    fi

    step "The agent itself"
    rm -f "${INSTALL_DIR}/${BINARY_NAME}"
    userdel "${SERVICE_USER}" >/dev/null 2>&1 || true
    success "Removed"

    echo
    info "Docker is left installed: this installer is not the only thing that uses it."
    info "Remember to remove this server in the dashboard too, under Servers."
    echo
}

main() {
    if [ -n "${UNINSTALL}" ]; then
        uninstall
        return
    fi
    print_header
    preflight
    install_docker
    install_wireguard
    install_binary
    setup_system
    enrol
    collect_settings
    write_config
    hand_over_data
    install_service
    bootstrap_infrastructure
    hand_over_data
    start_agent
    summary
}

main
