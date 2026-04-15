# Wallet Service

REST API для управления кошельками пользователей.

Запуск:

    docker compose up --build

После запуска сервис доступен на `http://localhost:8000`.

API:
- `POST /api/v1/wallets/{wallet_id}/operation`
- `GET /api/v1/wallets/{wallet_id}`

Тесты:

    pytest

