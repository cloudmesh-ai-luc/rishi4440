#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 1 || ( $1 != --configure && $1 != --mock && $1 != --live ) ]]; then
    echo "Usage: $0 --configure | --mock | --live" >&2
    echo "Set the Ollama URL and models in the deployment directory's .env for live mode." >&2
    exit 2
fi

project=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
if [[ -n ${RAG_GIT_URL:-} ]]; then
    checkout=${RAG_CHECKOUT:-$HOME/rag-release}
    ref=${RAG_GIT_REF:-main}
    if [[ ! -e $checkout ]]; then
        git clone --branch "$ref" -- "$RAG_GIT_URL" "$checkout"
    else
        [[ $(git -C "$checkout" remote get-url origin) == "$RAG_GIT_URL" ]]
        [[ $(git -C "$checkout" branch --show-current) == "$ref" ]]
        git -C "$checkout" pull --ff-only
    fi
    project="$checkout/${RAG_GIT_SUBDIR:-project}"
fi
if [[ $1 == --configure ]]; then
    python3 "$project/scripts/init-config.py"
    printf 'Configuration file: %s/.env\n' "$project"
    exit 0
fi
RAG_DOCKER_SUDO=1 RAG_REQUIRE_LOOPBACK=1 exec "$project/scripts/start.sh" "$1"
