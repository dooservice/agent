#!/usr/bin/env bash
# A NATS for the upgrade test, built the way the platform's is: operator mode, one
# account with JetStream, the JOBS and RESULTS streams, and signed credentials for the
# agent at the path it reads them from. Nothing here outlives the runner.
#
#   sudo bash scripts/test_nats.sh /var/lib/dooservice/nats.creds
set -euo pipefail

creds="$1"
port="${NATS_PORT:-4222}"
trust="$(mktemp -d)"
box() {
    docker run --rm --user "$(id -u):$(id -g)" -v "${trust}:/nsc" -e HOME=/nsc --network host natsio/nats-box:latest sh -c "$1"
}

box "
  set -e
  nsc add operator --name Test --sys >/dev/null
  nsc add account --name DOOSERVICE >/dev/null
  nsc edit account DOOSERVICE --js-disk-storage 1G --js-mem-storage 128M --js-streams -1 --js-consumer -1 >/dev/null
  nsc add user --account DOOSERVICE --name agent >/dev/null
  nsc generate creds --account DOOSERVICE --name agent > /nsc/agent.creds
  nsc generate config --mem-resolver > /nsc/server.conf
"
cat >> "${trust}/server.conf" <<CONF
port: ${port}
jetstream {
  store_dir: /data
}
CONF
docker run -d --name upgrade-nats --network host -v "${trust}:/etc/nats:ro" nats:2.10 -c /etc/nats/server.conf >/dev/null
for _ in $(seq 30); do
    box "nats --creds /nsc/agent.creds --server nats://127.0.0.1:${port} account info" >/dev/null 2>&1 && break
    sleep 1
done
box "
  set -e
  nats --creds /nsc/agent.creds --server nats://127.0.0.1:${port} stream add JOBS --subjects 'jobs.>' \
      --retention work --storage file --defaults >/dev/null
  nats --creds /nsc/agent.creds --server nats://127.0.0.1:${port} stream add RESULTS --subjects 'results.>' \
      --retention limits --storage file --defaults >/dev/null
"
install -o dooservice -g dooservice -m 600 "${trust}/agent.creds" "${creds}"
