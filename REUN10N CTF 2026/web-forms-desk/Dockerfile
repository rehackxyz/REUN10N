FROM php:8.3-apache

# Apache cannot resolve a fully qualified name inside the container and warns
# (AH00558) on every start; naming the server settles it.
RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername


RUN a2enmod headers \
 && printf 'ServerTokens Prod\nServerSignature Off\n' > /etc/apache2/conf-available/no-banner.conf \
 && a2enconf no-banner


# no PHP warnings on the wire; they go to the container log instead
COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini

COPY src/html/ /var/www/html/
COPY src/seed.php /usr/local/bin/seed.php

RUN mkdir -p /var/lib/formsdesk \
 && DESK_FLAG="rectf26{th3_f1x_th4t_m1ss3d_0n3_c0ntr0ll3r}" php /usr/local/bin/seed.php /var/lib/formsdesk/desk.sqlite \
 && chown -R www-data:www-data /var/lib/formsdesk

EXPOSE 80
