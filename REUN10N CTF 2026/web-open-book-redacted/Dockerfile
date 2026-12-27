FROM php:8.3-apache

# Apache cannot resolve a fully qualified name inside the container and warns
# (AH00558) on every start; naming the server settles it.
RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername



# no PHP warnings on the wire; they go to the container log instead
COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini

COPY src/html/ /var/www/html/
# the platform secret, one directory above the document root
COPY src/flag.php /var/www/flag.php

RUN a2enmod headers \
 && printf 'ServerTokens Prod\nServerSignature Off\n' > /etc/apache2/conf-available/no-banner.conf \
 && a2enconf no-banner
