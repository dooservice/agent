#!/usr/bin/env bash
#
# Updates an installed dooservice agent.
#
#   curl -fsSL https://get.dooservice.sh/update.sh | sudo bash
#
# Pin a version with --version 1.20.0. Bash rather than a subcommand of the agent
# itself: the file being replaced is the one that would be doing the replacing, and
# a binary cannot reliably overwrite itself while running.
#
# It downloads, proves the new binary runs, and only then swaps it in — a truncated
# download installs happily and dies later with an error about anything but the
# download.

set -euo pipefail

BINARY_NAME="dooservice-agent"
INSTALL_DIR="/usr/local/bin"
SERVICE_NAME="dooservice-agent"
SERVICE_USER="dooservice"
DATA_DIR="/var/lib/dooservice"

RELEASES_URL="${DOOSERVICE_RELEASES_URL:-https://get.dooservice.sh}"
AGENT_VERSION="${DOOSERVICE_AGENT_VERSION:-latest}"
RESTART=true

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; CYAN='\033[0;36m'; BOLD='\033[1m'; RESET='\033[0m'

info()    { echo -e "${CYAN}${BOLD}→${RESET} $*"; }
success() { echo -e "${GREEN}${BOLD}✓${RESET} $*"; }
warn()    { echo -e "${YELLOW}${BOLD}!${RESET} $*"; }
error()   { echo -e "\n${RED}${BOLD}✗${RESET} $*\n" >&2; exit 1; }

usage() {
    cat <<USAGE
Usage: update.sh [options]

  --version V     Install a specific release instead of the latest
  --no-restart    Replace the binary but leave the daemon on the old one
USAGE
}

while [ $# -gt 0 ]; do
    case "$1" in
        --version)    AGENT_VERSION="$2"; shift 2 ;;
        --no-restart) RESTART=false;      shift ;;
        --help|-h)    usage; exit 0 ;;
        *)            echo "Unknown option: $1" >&2; usage >&2; exit 1 ;;
    esac
done

[[ $EUID -eq 0 ]]          || error "Run as root: sudo bash update.sh"
command -v curl >/dev/null || error "curl is required"

target="${INSTALL_DIR}/${BINARY_NAME}"
[ -x "${target}" ] || error "No agent installed at ${target}. Use install.sh instead."

current="$("${target}" --version 2>/dev/null || echo "unknown")"
info "Installed: ${current}"

# From 1.85.0 the agent carries its own updater, which installs only what the
# signed release manifest names and puts the old binary back if the new one does
# not come up. Hand over to it unless a particular version was asked for.
#
# Judged by the version, not by asking for `update --help`: the CLI answers --help
# successfully even for a command it does not have.
UPDATER_SINCE="1.85.0"
has_updater() {
    [ "$(printf '%s\n%s\n' "${UPDATER_SINCE}" "${current}" | sort -V | head -n1)" = "${UPDATER_SINCE}" ]
}
if [ "${AGENT_VERSION}" = "latest" ] && [ "${RESTART}" = true ] && [ "${current}" != "unknown" ] && has_updater; then
    info "Handing over to the agent's own updater..."
    exec "${target}" update run --now
fi

staged="/tmp/${BINARY_NAME}.staged"
info "Downloading ${AGENT_VERSION}..."
curl -fsSL --retry 3 "${RELEASES_URL}/agent/${AGENT_VERSION}/${BINARY_NAME}" -o "${staged}" \
    || error "Could not download ${AGENT_VERSION} from ${RELEASES_URL}"
expected="$(curl -fsSL --retry 3 "${RELEASES_URL}/agent/${AGENT_VERSION}/${BINARY_NAME}.sha256" | tr -d '[:space:]')" \
    || { rm -f "${staged}"; error "Could not download the checksum of ${AGENT_VERSION}"; }
[ -n "${expected}" ] && [ "${expected}" = "$(sha256sum "${staged}" | cut -d' ' -f1)" ] \
    || { rm -f "${staged}"; error "The download does not match its checksum. Nothing was changed. Try again."; }

# Prove it runs before it replaces anything that works.
chmod +x "${staged}"
fetched="$("${staged}" --version 2>/dev/null)" \
    || { rm -f "${staged}"; error "That download is not a working agent — it arrived incomplete. Try again."; }

if [ "${fetched}" = "${current}" ]; then
    rm -f "${staged}"
    success "Already on ${current}."
    exit 0
fi

# `install` replaces in one move. Writing over the running binary in place is how an
# interrupted update leaves a server with no agent at all.
install -m 755 "${staged}" "${target}"
rm -f "${staged}"
success "Updated ${current} → ${fetched}"

if [ "${RESTART}" != true ]; then
    info "The daemon is still running ${current}. Restart it when ready:"
    info "  systemctl restart ${SERVICE_NAME}"
    exit 0
fi

# The unit file is rewritten as well as the binary. A version that needs a
# privilege the old unit did not grant — the tunnel to a relay needs one — would
# otherwise install fine and then fail at the one moment somebody is watching.
#
# Loud when it fails: this failing quietly is exactly how an agent ends up
# running a version whose unit it does not have.
"${target}" agent install >/dev/null 2>&1 \
    || warn "Could not rewrite the systemd unit. Run:  ${BINARY_NAME} agent install"

# WireGuard on a server installed before tunnels existed.
command -v wg >/dev/null 2>&1 || {
    export DEBIAN_FRONTEND=noninteractive
    apt-get install -y -qq wireguard-tools >/dev/null 2>&1 || true
}

systemctl restart "${SERVICE_NAME}"
for _ in $(seq 1 10); do
    systemctl is-active --quiet "${SERVICE_NAME}" && break
    sleep 1
done

systemctl is-active --quiet "${SERVICE_NAME}" || error "The agent did not come back. It said:
    journalctl -u ${SERVICE_NAME} -n 50 --no-pager"
success "Running ${fetched}"
