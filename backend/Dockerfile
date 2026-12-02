FROM node:20-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev || npm install --omit=dev
COPY server.js fishing.js import.js ads.js ./
# DB + uploads are mounted as a persistent volume in Coolify, not baked into image
RUN mkdir -p uploads
EXPOSE 3000
CMD ["node", "server.js"]
