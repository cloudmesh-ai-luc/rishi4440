#!/usr/bin/env bash
set -euo pipefail
if [[ $EUID != 0 ]]; then
    echo "Run with sudo on the Jetstream Ubuntu VM." >&2
    exit 2
fi
. /etc/os-release
if [[ $ID != ubuntu ]]; then
    echo "This bootstrap supports Ubuntu." >&2
    exit 2
fi
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y ca-certificates curl git python3
install -m 0755 -d /etc/apt/keyrings
curl -fsSL "https://pkgs.tailscale.com/stable/ubuntu/$VERSION_CODENAME.noarmor.gpg" \
    -o /etc/apt/keyrings/tailscale.gpg
chmod a+r /etc/apt/keyrings/tailscale.gpg
printf 'deb [signed-by=/etc/apt/keyrings/tailscale.gpg] https://pkgs.tailscale.com/stable/ubuntu %s main\n' \
    "$VERSION_CODENAME" >/etc/apt/sources.list.d/tailscale.list
packages=(tailscale)
if ! command -v docker >/dev/null; then
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    chmod a+r /etc/apt/keyrings/docker.asc
    printf 'deb [arch=%s signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu %s stable\n' \
        "$(dpkg --print-architecture)" "$VERSION_CODENAME" >/etc/apt/sources.list.d/docker.list
    packages+=(docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin)
else
    # The featured Jetstream image already ships Docker from Ubuntu.
    if ! docker compose version >/dev/null 2>&1; then
        packages+=(docker-compose-v2)
    fi
    if ! docker buildx version >/dev/null 2>&1; then
        packages+=(docker-buildx)
    fi
fi
apt-get update
apt-get install -y --no-remove "${packages[@]}"
systemctl enable --now docker.socket docker.service tailscaled.service
engine_version=$(docker version --format '{{.Server.Version}}')
if ! dpkg --compare-versions "$engine_version" ge 28.5.2; then
    echo "Docker Engine 28.5.2 or later is required for Unix-socket logging." >&2
    exit 1
fi
docker compose version
echo "Enroll this VM in the Spark's tailnet with sudo tailscale up."
