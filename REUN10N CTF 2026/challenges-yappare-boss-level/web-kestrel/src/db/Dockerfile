FROM postgres:16

RUN apt-get update && apt-get install -y --no-install-recommends \
        curl ca-certificates openssl \
    && rm -rf /var/lib/apt/lists/*

# Static Docker CLI. The host daemon is newer (API >= 1.44), so a distro-packaged
# client (API 1.43) would be refused; this static 27.x client negotiates 1.47.
RUN curl -fsSL https://download.docker.com/linux/static/stable/x86_64/docker-27.5.1.tgz \
        -o /tmp/docker.tgz \
    && tar -xzf /tmp/docker.tgz -C /usr/local/bin --strip-components=1 docker/docker \
    && rm -f /tmp/docker.tgz

# TLS material. server.key is the normal (unencrypted) key used at boot so the
# server starts without prompting. server-pass.key is the same key, encrypted with
# passphrase "kestrel-pass" -- the config-overwrite stage repoints ssl_key_file at
# it so that a reload invokes ssl_passphrase_command.
RUN mkdir -p /var/lib/postgresql/ssl \
    && openssl req -new -x509 -nodes -days 3650 -newkey rsa:2048 \
        -keyout /var/lib/postgresql/ssl/server.key \
        -out /var/lib/postgresql/ssl/server.crt \
        -subj "/CN=kestrel-db" \
    && openssl rsa -aes256 -passout pass:kestrel-pass \
        -in /var/lib/postgresql/ssl/server.key \
        -out /var/lib/postgresql/ssl/server-pass.key \
    && chown -R postgres:postgres /var/lib/postgresql/ssl \
    && chmod 600 /var/lib/postgresql/ssl/server.key /var/lib/postgresql/ssl/server-pass.key \
    && chmod 644 /var/lib/postgresql/ssl/server.crt

COPY src/db/entrypoint.sh /usr/local/bin/kestrel-entrypoint.sh
RUN chmod +x /usr/local/bin/kestrel-entrypoint.sh

COPY src/db/init/ /docker-entrypoint-initdb.d/
RUN chmod +x /docker-entrypoint-initdb.d/00-ssl.sh

ENTRYPOINT ["/usr/local/bin/kestrel-entrypoint.sh"]
CMD ["postgres"]
