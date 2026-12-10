#!/usr/bin/env bash
# Export reviewed source and templates. Runtime material stays in the development tree.
set -euo pipefail
if [[ $# != 1 || $1 != *.tar.gz ]]; then
    echo "Usage: $0 OUTPUT.tar.gz" >&2
    exit 2
fi
output=$(realpath -m -- "$1")
if [[ -e $output ]]; then
    echo "The output archive already exists." >&2
    exit 1
fi
cd "$(dirname "${BASH_SOURCE[0]}")/.."

if grep -Eq '^(MYSQL_ROOT_PASSWORD|MYSQL_PASSWORD|SHOP_ADMIN_PASSWORD|OLLAMA_BASE_URL)=.+$' .env.example ||
    grep -Eq '^(RAG_PUBLIC_HOST|RAG_ORIGIN_IP|RAG_CHAT_HASH)=.+$' deploy/jetstream/proxy.env.example; then
    echo "Remove deployment values from the example files before packaging." >&2
    exit 1
fi

files=(
    .dockerignore .env.example .gitignore
    Dockerfile compose.yaml compose.mock.yaml requirements.txt requirements-test.txt
    README.md jetstream-live-{architecture,deployment}.{dot,svg,png}
    results/{jetstream-verification.md,scenario-tests-v0.3.0.txt,jetstream-mock-smoke-20261209T231246Z.txt,jetstream-mock-smoke-20261209T231341Z.txt,jetstream-live-smoke-20261209T232117Z.txt,jetstream-readonly-checks.txt,jetstream-public-smoke-20261210T000102Z.txt,jetstream-public-smoke-images-20261210T000459Z.txt,jetstream-login-smoke-20261210T000748Z.txt}
    deploy/jetstream/{Caddyfile,auth.py,login.html,login.css,proxy.env.example,rag-caddy.conf,rag-chat-auth.service}
    fluent-bit/fluent-bit.conf investigator/{__init__,api}.py investigator/web/{index.html,chat.js,style.css}
    scripts/{chat,init-config,smoke,smoke_public}.py
    scripts/{start,package-release,jetstream-bootstrap,jetstream-deploy,jetstream-origin,jetstream-proxy-bootstrap,jetstream-proxy-configure,jetstream-storefront-url,jetstream-vm}.sh
    tests/{__init__,mock_ollama,test_api}.py
)
for file in "${files[@]}"; do
    if [[ ! -f $file || -L $file || $(realpath -- "$file") != "$PWD/$file" ]]; then
        echo "Expected a regular source file: $file" >&2
        exit 1
    fi
done
( set -o noclobber; tar -czf - -- "${files[@]}" > "$output" )
