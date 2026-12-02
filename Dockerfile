FROM nginx:alpine
COPY *.html /usr/share/nginx/html/
COPY *.json /usr/share/nginx/html/
COPY *.css /usr/share/nginx/html/
COPY *.js /usr/share/nginx/html/
COPY *.png /usr/share/nginx/html/
COPY *.jpg /usr/share/nginx/html/
COPY *.jpeg /usr/share/nginx/html/
COPY *.svg /usr/share/nginx/html/
COPY *.ico /usr/share/nginx/html/
COPY ads/ /usr/share/nginx/html/ads/
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
