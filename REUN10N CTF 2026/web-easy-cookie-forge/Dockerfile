FROM php:8.3-apache

# Apache cannot resolve a fully qualified name inside the container and warns
# (AH00558) on every start; naming the server settles it.
RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername


RUN a2enmod headers \
 && printf 'ServerTokens Prod\nServerSignature Off\n' > /etc/apache2/conf-available/no-banner.conf \
 && a2enconf no-banner

# every request goes to the front controller
RUN printf '<Directory /var/www/html>\n    FallbackResource /index.php\n</Directory>\n' \
      > /etc/apache2/conf-available/front-controller.conf \
 && a2enconf front-controller


# no PHP warnings on the wire; they go to the container log instead
COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini

COPY src/html/ /var/www/html/
RUN printf 'rectf26{c00k13s_4r3_n0t_4uth3nt1c4t10n}\n' > /var/www/flag.txt \
 && chown www-data:www-data /var/www/flag.txt

EXPOSE 80
