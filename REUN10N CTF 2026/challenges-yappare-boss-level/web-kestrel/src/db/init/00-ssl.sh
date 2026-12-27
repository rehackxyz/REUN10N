#!/bin/bash
# Append TLS settings directly to postgresql.conf (NOT postgresql.auto.conf),
# so a later rewrite of postgresql.conf can override them. ssl is a
# restart-context parameter, so it must be present before the server starts;
# the rest are sighup-context and are reloadable.
set -e
CFG="${PGDATA:-/var/lib/postgresql/data}/postgresql.conf"
{
  echo
  echo "# ---- kestrel TLS ----"
  echo "ssl = on"
  echo "ssl_cert_file = '/var/lib/postgresql/ssl/server.crt'"
  echo "ssl_key_file = '/var/lib/postgresql/ssl/server.key'"
  echo "ssl_passphrase_command = ''"
  echo "ssl_passphrase_command_supports_reload = on"
} >> "$CFG"
