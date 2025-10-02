import json
from aiokafka import AIOKafkaProducer
from typing import Optional
from helpers.config import settings
from datetime import datetime


KAFKA_BROKER = settings.KAFKA_BROKER

def json_serializer(value: dict) -> bytes:

    def default(obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError(f"Type {type(obj)} not serializable")

    return json.dumps(value, default=default).encode("utf-8")


class KafkaProducer:
    """
    Асинхронный Kafka-продюсер с сериализацией сообщений в JSON.
    Используется для отправки событий в Kafka.
    """

    def __init__(self):
        """Инициализация продюсера (без запуска)."""
        self.producer: Optional[AIOKafkaProducer] = None

    async def start(self):
        """Создаёт и запускает Kafka-продюсер."""
        self.producer = AIOKafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=json_serializer
        )
        await self.producer.start()

    async def stop(self):
        """Останавливает Kafka-продюсер, если он был запущен."""
        if self.producer:
            await self.producer.stop()

    async def send(self, topic: str, message: dict):
        """Отправляет сообщение в указанный Kafka-топик."""
        if not self.producer:
            raise RuntimeError("Kafka producer is not initialized.")
        await self.producer.send_and_wait(topic, message)


# Глобальный экземпляр (один на всё приложение)
kafka_producer = KafkaProducer()
