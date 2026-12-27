FROM php:8.3-apache

# Apache cannot resolve a fully qualified name inside the container and warns
# (AH00558) on every start; naming the server settles it.
RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername


RUN a2enmod rewrite \
 && printf '<Directory /var/www/html>\n    RewriteEngine On\n    RewriteCond %%{REQUEST_FILENAME} !-f\n    RewriteRule ^ /index.php [L]\n</Directory>\n' \
      > /etc/apache2/conf-available/front-controller.conf && a2enconf front-controller

COPY src/ /app-src/

# no PHP warnings on the wire; they go to the container log instead
COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini

COPY src/html/ /var/www/html/
RUN php /app-src/seed.php \
 && chown -R www-data:www-data /var/www/data

COPY flag.txt /var/www/flag.txt
RUN chown www-data:www-data /var/www/flag.txt && rm -rf /app-src

EXPOSE 80
