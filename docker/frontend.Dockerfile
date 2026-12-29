# Frontend : Nginx sert les fichiers statiques et relaie vers Flask
FROM nginxinc/nginx-unprivileged:stable-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY app/static /usr/share/nginx/html/static
