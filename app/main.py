import logging
import sys

from fastapi import FastAPI, Request

from .routers.v1 import wallets

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),  # Логирование в stdout/stderr
    ],
    force=True,
)
logger = logging.getLogger(__name__)

logger.info("Запуск приложения FastAPI")

app = FastAPI(title="Wallet API")

logger.info("Приложение FastAPI создано")

# Подключение маршрутизаторов
app.include_router(wallets.router)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Запрос начался: {request.method} {request.url}")
    try:
        response = await call_next(request)
        logger.info(
            f"Запрос завершился: {request.method} {request.url} -> {response.status_code}"
        )
        return response
    except Exception:
        logger.exception(
            f"Необработанное исключение для {request.method} {request.url}"
        )
        raise
