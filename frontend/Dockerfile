# Стадия сборки
FROM node:18-alpine AS builder
WORKDIR /app

# Установка зависимостей
COPY package*.json ./
RUN npm ci

# Копируем остальной код и собираем
COPY . .
RUN npm run build

# Стадия запуска
FROM nginx:stable-alpine
COPY --from=builder /app/build /usr/share/nginx/html

COPY nginx.http.conf nginx.https.conf /etc/nginx/
COPY docker-entrypoint.sh /docker-entrypoint.sh
# CRLF from Windows checkouts breaks shebang (exec: no such file or directory)
RUN sed -i 's/\r$//' /docker-entrypoint.sh && chmod +x /docker-entrypoint.sh

EXPOSE 80 443
ENTRYPOINT ["/bin/sh", "/docker-entrypoint.sh"]