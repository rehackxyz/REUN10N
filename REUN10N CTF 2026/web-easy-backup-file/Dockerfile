FROM php:8.3-apache

# Apache cannot resolve a fully qualified name inside the container and warns
# (AH00558) on every start; naming the server settles it.
RUN printf 'ServerName localhost\n' > /etc/apache2/conf-available/servername.conf \
 && a2enconf servername


# /old is browsable on purpose: that is the mistake being staged. The listing is
# styled so it reads like a file browser rather than a default autoindex page.
RUN printf '<Directory /var/www/html/old>\n    Options +Indexes\n    IndexOptions FancyIndexing HTMLTable Charset=UTF-8 NameWidth=* SuppressDescription\n    IndexStyleSheet "/ui/index.css"\n</Directory>\n' \
      > /etc/apache2/conf-available/old-index.conf && a2enconf old-index

# front controller: unknown paths go to index.php, but real files and real
# directories are served as they are (that is what keeps /old/ browsable)
RUN a2enmod rewrite \
 && printf '<Directory /var/www/html>\n    RewriteEngine On\n    RewriteCond %%{REQUEST_FILENAME} !-f\n    RewriteCond %%{REQUEST_FILENAME} !-d\n    RewriteRule ^ /index.php [L]\n</Directory>\n' \
      > /etc/apache2/conf-available/front-controller.conf && a2enconf front-controller


# no PHP warnings on the wire; they go to the container log instead
COPY src/php.ini /usr/local/etc/php/conf.d/zz-rectf.ini

COPY src/html/ /var/www/html/
RUN printf 'rectf26{b4ckup_f1l3s_d0nt_g3t_d3l3t3d}\n' > /var/www/flag.txt \
 && chown www-data:www-data /var/www/flag.txt

EXPOSE 80
