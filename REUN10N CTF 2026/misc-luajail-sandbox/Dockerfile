FROM debian:bookworm-slim

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        lua5.4 socat \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -u 1004 -m luacon

COPY src/jail.lua /app/jail.lua
RUN printf 'rectf26{lu4_s4ndb0x_f4llthr0ugh_1s_th3_bug}\n' > /flag \
 && chmod 644 /flag

USER luacon
EXPOSE 9999
CMD ["socat", "TCP-LISTEN:9999,reuseaddr,fork", "EXEC:/usr/bin/lua5.4 /app/jail.lua,stderr"]
