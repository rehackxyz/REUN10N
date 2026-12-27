FROM ubuntu:22.04

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        gcc make libc6-dev socat ca-certificates \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY src/ /app/src/
RUN make -C /app/src && cp /app/src/archive /app/archive \
 && strip /app/archive && make -C /app/src clean

# the flag the appliance protects: readable only by the daemon's own user
COPY flag.txt /flag
RUN chown nobody:nogroup /flag && chmod 400 /flag

COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

EXPOSE 1337
USER nobody
CMD ["/docker-entrypoint.sh"]
