#!/usr/bin/env bash
set -euo pipefail
if [[ $EUID != 0 ]]; then
    echo "Run with sudo on the Ubuntu 24.04 proxy VM." >&2
    exit 2
fi
. /etc/os-release
[[ $ID == ubuntu && $VERSION_CODENAME == noble ]]
export DEBIAN_FRONTEND=noninteractive
apt-get update -o Acquire::Languages=none -qq
apt-get install -y --no-remove ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/noble.noarmor.gpg -o /etc/apt/keyrings/tailscale.gpg
curl -fsSL https://dl.cloudsmith.io/public/caddy/stable/gpg.key |
    gpg --dearmor --yes -o /etc/apt/keyrings/caddy-stable.gpg
chmod a+r /etc/apt/keyrings/{tailscale,caddy-stable}.gpg
printf '%s\n' 'deb [signed-by=/etc/apt/keyrings/tailscale.gpg] https://pkgs.tailscale.com/stable/ubuntu noble main' >/etc/apt/sources.list.d/tailscale.list
printf '%s\n' 'deb [signed-by=/etc/apt/keyrings/caddy-stable.gpg] https://dl.cloudsmith.io/public/caddy/stable/deb/debian any-version main' >/etc/apt/sources.list.d/caddy-stable.list
apt-get update -o Acquire::Languages=none -qq
apt-get install -y --no-remove caddy tailscale python3-bcrypt
systemctl enable --now tailscaled
caddy version
