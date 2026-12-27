FROM ruby:3.3-slim

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends socat \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -u 1003 -m console

COPY src/jail.rb /app/jail.rb
RUN printf 'rectf26{rubyj41l_w0rd_b0und4r13s_h4v3_g4ps}\n' > /flag \
 && chmod 644 /flag

USER console
EXPOSE 9999
CMD ["socat", "TCP-LISTEN:9999,reuseaddr,fork", "EXEC:/usr/local/bin/ruby /app/jail.rb,stderr"]
