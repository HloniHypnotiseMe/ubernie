FROM nginx:alpine
COPY *.html /usr/share/nginx/html/
COPY *.json /usr/share/nginx/html/
COPY assets/ /usr/share/nginx/html/assets/
COPY business/ /usr/share/nginx/html/business/ 2>/dev/null || true
EXPOSE 80
