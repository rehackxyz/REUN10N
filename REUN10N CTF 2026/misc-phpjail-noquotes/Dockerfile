FROM php:8.3-cli

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends socat \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -u 1002 -m scratch

COPY src/jail.php /app/jail.php
RUN printf 'rectf26{ch4r_ch4r_ch4r_n0_qu0t3s_n33d3d}\n' > /flag \
 && chmod 644 /flag

USER scratch
EXPOSE 9999
CMD ["socat", "TCP-LISTEN:9999,reuseaddr,fork", "EXEC:/usr/local/bin/php /app/jail.php,stderr"]
