#!/usr/bin/env bash
set -euo pipefail
if [[ $EUID != 0 || $# != 1 ]]; then
    echo "Usage: sudo $0 PROXY_ENV_FILE" >&2
    exit 2
fi
project=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
CADDY_ENV=$1
/usr/bin/python3 -c 'import bcrypt'
caddy validate --config "$project/deploy/jetstream/Caddyfile" --envfile "$CADDY_ENV"
install -m0600 "$CADDY_ENV" /etc/caddy/rag.env
install -Dm644 "$project/deploy/jetstream/rag-caddy.conf" /etc/systemd/system/caddy.service.d/rag-caddy.conf
install -m644 "$project/deploy/jetstream/Caddyfile" /etc/caddy/Caddyfile
install -Dm644 "$project/investigator/web/index.html" /srv/rag-chat/index.html
install -Dm644 "$project/investigator/web/chat.js" /srv/rag-chat/assets/chat.js
install -Dm644 "$project/investigator/web/style.css" /srv/rag-chat/assets/style.css
install -Dm644 "$project/deploy/jetstream/login.css" /srv/rag-chat/assets/login.css
install -Dm644 "$project/deploy/jetstream/auth.py" /srv/rag-auth/auth.py
install -Dm644 "$project/deploy/jetstream/login.html" /srv/rag-auth/login.html
install -m644 "$project/deploy/jetstream/rag-chat-auth.service" /etc/systemd/system/rag-chat-auth.service
systemctl daemon-reload
systemctl enable rag-chat-auth
systemctl restart rag-chat-auth
systemctl enable caddy
systemctl restart caddy
