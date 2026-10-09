#!/usr/bin/env bash
# The update every server is about to take, taken first on this runner.
#
# The agent servers run today is installed as a server has it — its own user, its units,
# its root updater — and connected to a NATS of its own. Then its own updater installs
# this build from a manifest signed for this machine alone, served from here. It fails
# where a server would: a unit that is not written, an updater that dies after replacing
# itself, an agent that never reports healthy, a gitd that does not answer.
#
# The release is laid out and its manifest signed beforehand, by the workflow, in the
# directory given: agent/manifest.json, agent/<version>/…, gitd/<version>/….
#
#   sudo bash scripts/upgrade_test.sh <version> <served-directory>
set -euo pipefail

version="$1"
served="$2"

wait_for() {
    local seconds="$1"; shift
    for _ in $(seq "${seconds}"); do "$@" && return 0; sleep 1; done
    return 1
}

reports() {
    grep -q "\"version\": \"$1\"" /var/lib/dooservice/update/health.json 2>/dev/null
}

docker run -d --name upgrade-nats -p 4222:4222 nats:2.10 >/dev/null
id -u dooservice >/dev/null 2>&1 || useradd --system --uid 1500 --create-home --shell /usr/sbin/nologin dooservice
usermod -aG docker dooservice
install -d -o dooservice -g dooservice /var/lib/dooservice

curl -fsSL https://get.dooservice.sh/agent/latest/dooservice-agent -o /usr/local/bin/dooservice-agent
chmod 755 /usr/local/bin/dooservice-agent
previous="$(/usr/local/bin/dooservice-agent --version)"
echo "Servers run ${previous} today; updating it to ${version}"

cat > /var/lib/dooservice/agent.toml <<TOML
nats_url = "nats://127.0.0.1:4222"
releases_url = "http://127.0.0.1:8080"
server_ip = "127.0.0.1"
heartbeat_interval = 5
TOML
chown dooservice:dooservice /var/lib/dooservice/agent.toml
/usr/local/bin/dooservice-agent agent install
systemctl start dooservice-agent
wait_for 120 reports "${previous}" || { journalctl -u dooservice-agent --no-pager | tail -50; exit 1; }

python3 -m http.server 8080 --directory "${served}" >/dev/null 2>&1 &

/usr/local/bin/dooservice-agent update run --now
installed="$(/usr/local/bin/dooservice-agent --version)"
[ "${installed}" = "${version}" ] || { echo "the updater left ${installed}, not ${version}"; exit 1; }
wait_for 60 reports "${version}" || { echo "${version} never reported healthy"; exit 1; }
systemctl cat dooservice-gitd >/dev/null || { echo "gitd has no unit"; exit 1; }
systemctl is-active --quiet dooservice-gitd || { journalctl -u dooservice-gitd --no-pager | tail -30; exit 1; }
[ -S /run/dooservice/gitd.sock ] || { echo "gitd is not listening"; exit 1; }
/usr/local/bin/dooservice-agent update run
grep -q '"failed_step":""' /var/lib/dooservice-updater/state.json || { cat /var/lib/dooservice-updater/state.json; exit 1; }
echo "${previous} updated itself to ${version}, with gitd answering"
