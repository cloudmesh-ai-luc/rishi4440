#!/usr/bin/env bash
set -euo pipefail
if [[ $EUID != 0 || $# != 1 ]]; then
    echo "Usage: sudo $0 PROXY_TAILSCALE_IPV4" >&2
    exit 2
fi
proxy_ip=$1
origin_ip=$(tailscale ip -4)
python3 - "$proxy_ip" "$origin_ip" <<'PY'
import ipaddress
import sys

tailnet = ipaddress.IPv4Network("100.64.0.0/10")
if any(ipaddress.IPv4Address(value) not in tailnet for value in sys.argv[1:]):
    raise SystemExit("Use the verified proxy and app Tailscale IPv4 addresses.")
PY

for port in 8080 8800; do
    unit="rag-origin-$port"
    cat >"/etc/systemd/system/$unit.socket" <<UNIT
[Unit]
Description=Private RAG origin socket on port $port
After=tailscaled.service

[Socket]
ListenStream=$origin_ip:$port
BindToDevice=tailscale0
FreeBind=yes
IPAddressDeny=any
IPAddressAllow=$proxy_ip/32

[Install]
WantedBy=sockets.target
UNIT
    cat >"/etc/systemd/system/$unit.service" <<UNIT
[Unit]
Description=Forward RAG origin port $port to the loopback application

[Service]
ExecStart=/usr/lib/systemd/systemd-socket-proxyd --exit-idle-time=5min 127.0.0.1:$port
DynamicUser=yes
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
UNIT
done
systemd-analyze verify /etc/systemd/system/rag-origin-{8080,8800}.socket
systemctl daemon-reload
systemctl enable rag-origin-8080.socket rag-origin-8800.socket
systemctl restart rag-origin-8080.socket rag-origin-8800.socket
