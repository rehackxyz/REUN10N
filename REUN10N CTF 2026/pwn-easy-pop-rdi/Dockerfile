FROM ubuntu:22.04
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends socat gcc make libc6-dev \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY src/ /app/src/
RUN make -C /app/src && cp /app/src/poprdi /app/poprdi && make -C /app/src clean
COPY flag.txt /flag
RUN chown nobody:nogroup /flag && chmod 400 /flag
COPY entry.sh /entry.sh
RUN chmod +x /entry.sh
EXPOSE 1337
USER nobody
CMD ["/entry.sh"]
