#!/usr/bin/env python3
"""Create a private Compose configuration without overwriting existing settings."""
import os
from pathlib import Path
import secrets


project = Path(__file__).resolve().parent.parent
target = project / ".env"
passwords = {
    "MYSQL_ROOT_PASSWORD": secrets.token_hex(24),
    "MYSQL_PASSWORD": secrets.token_hex(24),
    "SHOP_ADMIN_PASSWORD": "Aa9" + secrets.token_hex(16),
}
lines = (project / ".env.example").read_text().splitlines()
for index, line in enumerate(lines):
    name, separator, _ = line.partition("=")
    if separator and name in passwords:
        lines[index] = f"{name}={passwords[name]}"
try:
    descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    print("Using existing .env.")
else:
    with os.fdopen(descriptor, "w") as config:
        config.write("\n".join(lines) + "\n")
    print("Created private .env.")
