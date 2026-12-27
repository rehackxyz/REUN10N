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

RUN mkdir -p /var/www/html/cache /var/lib/notebox \
 && printf 'rectf26{s3c0nd_0rd3r_un53r14l1z3_15_th3_r34l_bug}\n' > /var/lib/notebox/flag \
 && chown -R www-data:www-data /var/www/html/cache /var/lib/notebox

EXPOSE 80
