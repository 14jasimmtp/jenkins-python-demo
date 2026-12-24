#!/usr/bin/env bash
# Run from WSL Bash. The controller and the node definition must exist first.
set -euo pipefail
cd "$(dirname "$0")"
umask 077
mkdir -p .local
chmod 700 .local
read -r -s -p 'Paste only the secret from the linux-1 page, then press Enter: ' key
printf '\n'
if [[ ! "$key" =~ ^[[:xdigit:]]{64}$ ]]; then
    echo 'Expected 64 hex digits. Copy only the value after -secret, without quotes or spaces.' >&2
    exit 1
fi
printf '%s\n' "$key" > .local/agent_key
unset key
chmod 600 .local/agent_key
# Compose mounts the file into the agent. The Jenkins user in that image is UID 1000.
if [[ "$(id -u)" != 1000 ]]; then
    if ! command -v setfacl >/dev/null; then
        echo 'Install the Linux acl package (sudo apt-get install acl), then run this script again.' >&2
        exit 1
    fi
    setfacl -m u:1000:r .local/agent_key
fi
docker compose up -d --build --force-recreate --no-deps agent
echo 'Check Manage Jenkins > Nodes > linux-1. For connection details, run docker compose logs --tail=30 agent.'
