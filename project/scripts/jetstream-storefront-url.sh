#!/usr/bin/env bash
set -euo pipefail
if [[ $# != 2 || ! $1 =~ ^[A-Za-z0-9.-]+(:[0-9]+)?$ || ! $2 =~ ^[01]$ ]]; then
    echo "Usage: $0 STOREFRONT_HOST SSL_ENABLED (0 or 1)" >&2
    exit 2
fi
host=$1
ssl=$2

# The demo has one main shop. Only its public URL and global SSL flags change.
sudo docker compose exec -T mysql sh -ec '
    MYSQL_PWD="$MYSQL_PASSWORD" mysql -h 127.0.0.1 -u "$MYSQL_USER" "$MYSQL_DATABASE" --batch
' <<SQL
START TRANSACTION;
UPDATE ps_shop_url SET domain = '$host', domain_ssl = '$host' WHERE id_shop = 1 AND main = 1;
UPDATE ps_configuration SET value = '$ssl' WHERE name IN ('PS_SSL_ENABLED', 'PS_SSL_ENABLED_EVERYWHERE');
COMMIT;
SELECT domain, domain_ssl FROM ps_shop_url WHERE id_shop = 1 AND main = 1;
SELECT name, value FROM ps_configuration WHERE name IN ('PS_SSL_ENABLED', 'PS_SSL_ENABLED_EVERYWHERE');
SQL

# PrestaShop's generated product-image rules match the canonical host.
sudo docker compose exec -T --user www-data prestashop php -r '
    $_SERVER["HTTP_HOST"] = $argv[1];
    require "config/config.inc.php";
    if (!Tools::generateHtaccess()) {
        exit(1);
    }
' "$host"
