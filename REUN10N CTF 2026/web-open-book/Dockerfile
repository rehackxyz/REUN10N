FROM php:8.3-apache

# Apache cannot resolve a fully qualified name inside the container and warns
# (AH00558) on every start; naming the server settles it.
RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername


# The portal itself lives in the web root ...

# no PHP warnings on the wire; they go to the container log instead
COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini

COPY src/html/ /var/www/html/

# ... the deploy-time secrets sit one level above it.
COPY src/flag.php /var/www/flag.php

RUN chown -R root:www-data /var/www \
 && chmod 750 /var/www/flag.php \
 && chmod -R a+rX /var/www/html

EXPOSE 80
