# PrintingHouse

Проект "PrintingHouse" — веб-приложение для расчёта и управления печатными заказами (backend на Python/FastAPI, frontend на React, PostgreSQL).

## Быстрый старт (Docker)
Требуется: Docker и Docker Compose.

1. Скопируйте `.env.example` в `.env` в корне проекта и задайте секреты (см. раздел «Переменные окружения»).
2. Собрать и запустить контейнеры:

   docker compose up --build

3. Frontend — порт 80 (HTTP) или 443 (HTTPS). Nginx в сервисе `frontend` проксирует `/api/` и `/auth/` на `backend:8080`. Прямой доступ к API и Swagger: `http://<host>:8080/docs`. PostgreSQL с хоста: порт из `DB_PORT` (по умолчанию 9742).

### HTTPS для UI

По умолчанию UI доступен только по HTTP. Чтобы включить TLS в контейнере `frontend`:

1. Положите сертификат и ключ в каталог `certs/` (по умолчанию монтируется в `/etc/nginx/ssl`), имена файлов: `fullchain.pem` и `privkey.pem`. Для локальной проверки можно выпустить самоподписанный сертификат:

   ```sh
   openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
     -keyout certs/privkey.pem -out certs/fullchain.pem \
     -subj "/CN=localhost"
   ```

2. В `.env` задайте `HTTPS_ENABLED=true` (при необходимости `OUTER_HTTPS_PORT`).

3. Пересоберите и запустите: `docker compose up --build`.

HTTP (порт 80) будет перенаправлять на HTTPS. API для браузера по-прежнему идёт через тот же origin (`/api`, `/auth`); отдельно настраивать URL фронтенда не нужно.

Compose перед стартом backend применяет миграции Alembic. Внутри контейнеров он сам ставит `DB_HOST=db`, `DB_PORT=5432` и `SERVER_HOST=0.0.0.0`, поэтому один `.env` подходит и для Docker, и для запуска на хосте.

Если раньше база поднималась с `user: root`, существующий volume `pgdata` может не открыться от пользователя postgres: `docker compose down -v` и повторный `up` (данные в volume пропадут).

## Переменные окружения
Пример значений: `.env.example`. Обязательные для Docker: `JWT_SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`. Остальные имеют значения по умолчанию в compose и в коде.

`JWT_SECRET_KEY`, `ADMIN_USERNAME`, `ADMIN_PASSWORD` нужны, когда таблица `users` пуста: при старте создаётся один пользователь с ролью `engineer`; сменить роль можно только напрямую в базе данных. Пустой или отсутствующий `JWT_SECRET_KEY`, а также пустые `ADMIN_USERNAME` / `ADMIN_PASSWORD` при пустой таблице `users` не дают процессу поднять HTTP-сервер.

`CORS_ALLOW_ORIGINS` — список origin через запятую, которые backend отражает в заголовках CORS. Пустое или отсутствующее значение означает, что cross-origin-запросы из браузера к API не проходят проверку CORS. В Docker UI и API обычно с одного origin (nginx); переменная нужна, если интерфейс открыт на другом origin, чем API.

`POST /auth/register` создаёт пользователя с ролью `unassigned`. Рабочая роль (`sales-manager` или `engineer`) назначается только правкой записи в базе данных.

Значения `DB_HOST`, `DB_PORT`, `SERVER_HOST` в `.env` используются при локальном запуске (`localhost` и опубликованный порт Postgres). В контейнерах их подменяет compose.

Примечание: для локального запуска фронтенда запустите backend на `localhost:8080` и выполните `npm start` в `frontend/`. Dev-сервер CRA проксирует запросы к API на `http://localhost:8080` (поле `proxy` в `frontend/package.json`). Переменные окружения не нужны.

## Миграции
Миграции выполняются с помощью Alembic. Для ручного применения:

alembic -c backend/storage/alembic.ini upgrade head

Команда создаёт схему хранения для `new_core`: каталоги оборудования и операторов, заказы, тиражи, справочные материалы. Подключение к PostgreSQL берётся из переменных окружения `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `DB_NAME` (см. раздел «Переменные окружения»).

После `upgrade head` таблицы пустые: строк в каталогах и заказах нет. Миграция не переносит данные из удалённой схемы Workplace и не копирует старые заказы.

## AI-агенты
Настройка AI-агентов и структура `.agents/`: [.agents/docs/onboarding.md](.agents/docs/onboarding.md).
