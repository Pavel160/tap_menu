import os
import yaml
import faust
import logging
from faust_app.events import OrderCreatedEv, OrderPaidEv
from database.clickhouse import clickhouse_client
from faust_app.service import CHLifespanService

# Настройка логирования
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
logger = logging.getLogger("faust_app")

# Приложение
app = faust.App(
    id="tap_menu_consumer",
    broker="kafka://kafka:9092",
    store="memory://"
)

# Добавляем наш сервис к приложению, передавая ему объект app
@app.service
class CHService(CHLifespanService):
    pass

# Топики
order_created_topic = app.topic("order_created", value_type=OrderCreatedEv)
order_paid_topic = app.topic("order_paid", value_type=OrderPaidEv)

# Заказ создан
@app.agent(order_created_topic)
async def handle_order_created(stream):
    async for event in stream:
        try:
            await clickhouse_client.insert("order_analytics_realtime", [{
                "order_id": event.order_id,
                "total_amount": event.total_amount,
                "status": event.status,
                "timestamp": event.timestamp
            }])
            logger.info(f"[OrderCreated] Заказ {event.order_id} записан в ClickHouse.")
        except Exception as e:
            logger.error(f"Ошибка обработки создания заказа {event.order_id}: {e}", exc_info=True)

# Заказ оплачен
@app.agent(order_paid_topic)
async def handle_order_paid(stream):
    async for event in stream:
        try:
            await clickhouse_client.insert("order_payments_realtime", [{
                "order_id": event.order_id,
                "total_amount": event.total_amount,
                "status": event.status,
                "timestamp": event.timestamp
            }])
            logger.info(f"[OrderPaid] Оплата заказа {event.order_id} записана в ClickHouse.")
        except Exception as e:
            logger.error(f"Ошибка обработки оплаты заказа {event.order_id}: {e}", exc_info=True)

