FROM php:8.3-apache

RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername \
 && a2enmod rewrite \
 && printf '<Directory /var/www/html>\n    RewriteEngine On\n    RewriteRule ^developmentserver/metadatauploader$ /upload.php [L]\n</Directory>\n' \
      > /etc/apache2/conf-available/nw.conf && a2enconf nw

COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini
COPY src/html/ /var/www/html/
RUN mkdir -p /var/www/data/uploads \
 && printf 'rectf26{un4uth_upl04d_plu5_tr4v3rs4l_plu5_w3b5h3ll}\n' > /var/www/flag.txt \
 && chown -R www-data:www-data /var/www/data /var/www/flag.txt \
 && chmod 644 /var/www/flag.txt

EXPOSE 80
