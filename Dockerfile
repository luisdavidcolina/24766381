FROM ubuntu:latest

RUN apt-get update -y && apt-get upgrade -y && \
    apt-get install -y apache2 apache2-utils ssl-cert \
    python3 python3-pip libapache2-mod-wsgi-py3

RUN a2enmod wsgi

COPY . /var/www/html

RUN cp /var/www/html/conf-apache/mod-wsgi.conf /etc/apache2/conf-available/ && \
    a2enconf mod-wsgi

EXPOSE 80

CMD ["apache2ctl", "-D", "FOREGROUND"]
