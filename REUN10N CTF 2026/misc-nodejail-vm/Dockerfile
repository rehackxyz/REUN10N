FROM node:22-slim

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends socat \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -u 1001 -m expr

COPY src/jail.js /app/jail.js
RUN printf 'rectf26{js_1d3nt1f13rs_h4v3_3sc4p3s}\n' > /flag \
 && chmod 644 /flag /app/jail.js

USER expr
EXPOSE 9999
CMD ["socat", "TCP-LISTEN:9999,reuseaddr,fork", "EXEC:/usr/local/bin/node /app/jail.js,stderr"]
