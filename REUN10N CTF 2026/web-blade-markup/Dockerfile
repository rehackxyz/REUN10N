FROM php:8.3-apache

# Apache cannot resolve a fully qualified name inside the container and warns
# (AH00558) on every start; naming the server settles it.
RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername


COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

# the templating engine the product renders markup with
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends unzip \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /app \
 && cd /app \
 && composer require --no-interaction --no-progress illuminate/view:^11.0 \
 && rm -rf /root/.composer /root/.cache

RUN a2enmod headers rewrite \
 && printf 'ServerTokens Prod\nServerSignature Off\n' > /etc/apache2/conf-available/no-banner.conf \
 && a2enconf no-banner

# every request goes to the front controller
RUN printf '<Directory /var/www/html>\n    FallbackResource /index.php\n</Directory>\n' \
      > /etc/apache2/conf-available/front-controller.conf \
 && a2enconf front-controller

COPY src/env.example /app/.env

# no PHP warnings on the wire; they go to the container log instead
COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini

COPY src/html/ /var/www/html/
COPY src/seed.php /usr/local/bin/seed.php

RUN mkdir -p /var/lib/paperdesk /tmp/paperdesk-views \
 && php /usr/local/bin/seed.php /var/lib/paperdesk/paperdesk.sqlite \
 && chown -R www-data:www-data /var/lib/paperdesk /tmp/paperdesk-views

EXPOSE 80
