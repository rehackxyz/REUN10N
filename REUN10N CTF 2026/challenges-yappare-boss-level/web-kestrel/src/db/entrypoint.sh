#!/bin/bash
set -e

# The host Docker socket is exposed (group "docker", gid 109 on the host).
# Put the postgres OS user into a group with that gid so the service account can
# talk to the socket after the config-overwrite stage.
groupadd -g 109 dockerhost 2>/dev/null || true
usermod -aG dockerhost postgres 2>/dev/null || true

exec /usr/local/bin/docker-entrypoint.sh "$@"
