#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 1 || ( $1 != --mock && $1 != --live ) ]]; then
    echo "Usage: $0 --mock | --live" >&2
    exit 2
fi
cd "$(dirname "${BASH_SOURCE[0]}")/.."
python3 scripts/init-config.py
mkdir -p .runtime

compose=(docker compose)
if [[ ${RAG_DOCKER_SUDO:-0} == 1 ]]; then
    compose=(sudo docker compose)
fi

if [[ $1 == --mock ]]; then
    compose+=(-f compose.yaml -f compose.mock.yaml)
else
    # Read Compose's effective configuration without printing secrets.
    "${compose[@]}" config --format json | python3 -c '
import json
import sys
from urllib.parse import urlsplit

env = json.load(sys.stdin)["services"]["investigator"]["environment"]
url = urlsplit(env.get("OLLAMA_BASE_URL") or "")
models = ("OLLAMA_CHAT_MODEL", "OLLAMA_EMBED_MODEL")
valid_url = url.scheme in {"http", "https"} and url.hostname and url.username is None
if not valid_url or not all(env.get(name) for name in models):
    raise SystemExit("Set OLLAMA_BASE_URL, OLLAMA_CHAT_MODEL, and OLLAMA_EMBED_MODEL in .env for live inference.")
'
fi

if [[ ${RAG_REQUIRE_LOOPBACK:-0} == 1 ]]; then
    "${compose[@]}" config --format json | python3 -c '
import json
import sys

ports = json.load(sys.stdin)["services"]["prestashop"]["ports"]
if any(port.get("host_ip") != "127.0.0.1" for port in ports):
    raise SystemExit("Set SHOP_BIND=127.0.0.1 in .env for Jetstream deployment.")
'
fi
"${compose[@]}" config --quiet
"${compose[@]}" up --build -d --wait --wait-timeout 300
if [[ $1 == --live ]]; then
    "${compose[@]}" -f compose.yaml -f compose.mock.yaml stop ollama-mock
fi
"${compose[@]}" ps
