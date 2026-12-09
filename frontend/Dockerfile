FROM nginx:1.28-alpine

# Configuracion del sitio y proxy /api/
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Archivos estaticos del portal
COPY src/ /usr/share/nginx/html/

EXPOSE 80
