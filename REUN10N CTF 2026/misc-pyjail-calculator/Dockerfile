FROM python:3.12-slim

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends socat \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -u 1000 -m calc

COPY src/jail.py /app/jail.py
RUN chmod 755 /app/jail.py
RUN printf 'rectf26{pyj4il_dund3rs_4r3_just_str1ngs}\n' > /flag \
 && chmod 644 /flag

USER calc
EXPOSE 9999
CMD ["socat", "TCP-LISTEN:9999,reuseaddr,fork", "EXEC:/app/jail.py,stderr"]
