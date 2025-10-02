from contextlib import asynccontextmanager 
from database.create_tables import create_clickhouse_tables
from fastapi import FastAPI
from app.routes import (
    order_route, menu_route, payment_route,
    order_item_route, menu_route, payment_route,
    analytics_route, metric_event_route
)
from database.postgres import postgres_client
from database.redis import redis_client
from kafka.producer import kafka_producer
from database.clickhouse import clickhouse_client
import logging.config
import yaml
import os


# --- Функция для настройки логирования ---
def setup_logging():
    config_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        '..', 'logs', 'logging_config.yaml'
    )

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f.read())
            logging.config.dictConfig(config)
    except Exception as e:
        logging.basicConfig(level=logging.DEBUG)
        logging.debug(f"Ошибка при настройке логирования: {e}", exc_info=True)

setup_logging()

# --- Получаем основной логгер для API ---
logger = logging.getLogger('tap_menu')

# --- Функция Lifespan для управления жизненным циклом приложения ---
@asynccontextmanager
async def app_lifespan(app: FastAPI):
    logger.info("FastAPI приложение готовится к запуску (Lifespan 'startup').")
    try:
        # Подключение к PostgreSQL
        await postgres_client.connect()
        logger.info("PostgreSQL клиент подключен.")

        # Подключение к Redis
        await redis_client.connect()
        logger.info("Redis клиент подключен.")

        # Запуск Kafka Producer
        await kafka_producer.start()
        logger.info("Kafka Producer запущен.")

        # Подключение к ClickHouse
        await clickhouse_client.connect()
        logger.info("ClickHouse клиент подключен.")

        # Создание таблиц ClickHouse
        await create_clickhouse_tables()
        logger.info("Таблицы ClickHouse проверены/созданы.")

    except Exception as e:
        logger.critical(f"КРИТИЧЕСКАЯ ОШИБКА при инициализации ресурсов: {e}", exc_info=True)
        # В случае критической ошибки инициализации, лучше поднять исключение,
        # чтобы приложение не запускалось в нерабочем состоянии.
        raise

    yield

    logger.info("FastAPI приложение завершает работу (Lifespan 'shutdown').")
    try:
        # Закрытие соединения с PostgreSQL
        await postgres_client.disconnect()
        logger.info("PostgreSQL клиент отключен.")

        # Закрытие Redis
        await redis_client.close()
        logger.info("Redis клиент отключен.")

        # Остановка Kafka Producer
        await kafka_producer.stop()
        logger.info("Kafka Producer остановлен.")

        # Отключение от ClickHouse
        await clickhouse_client.disconnect()
        logger.info("ClickHouse клиент отключен.")

    except Exception as e:
        logger.error(f"Ошибка при завершении ресурсов: {e}", exc_info=True)


# --- Инициализация FastAPI приложения ---
app = FastAPI(
    title="Tap Menu API",
    version="0.1.0",
    description="API для обработки заказов в сегменте общественного питания.",

    lifespan=app_lifespan,
)
logger.info("FastAPI приложение 'Tap Menu' инициализировано.")


# --- Роуты ---
app.include_router(order_route.router)
app.include_router(order_item_route.router)
app.include_router(menu_route.router)
app.include_router(payment_route.router)
app.include_router(analytics_route.router)
app.include_router(metric_event_route.router)
