import logging
from mode import Service
from database.clickhouse import clickhouse_client

logger = logging.getLogger("faust_app.service")

class CHLifespanService(Service):
    """
    Кастомный сервис для управления жизненным циклом подключения к ClickHouse.
    Он подключается при старте приложения и отключается при его остановке.
    """

    async def start(self) -> None:
        """
        Метод, который вызывается при старте Faust приложения.
        Здесь мы подключаемся к ClickHouse.
        """
        await super().start()
        logger.info("CHLifespanService: Попытка подключения к ClickHouse...")
        try:
            await clickhouse_client.connect()
            logger.info("CHLifespanService: Успешно подключено к ClickHouse.")
        except Exception as e:
            logger.critical(
                f"CHLifespanService: Критическая ошибка подключения к ClickHouse: {e}."
                f"Приложение не будет запущено.",exc_info=True)
            raise

    async def stop(self) -> None:
        """
        Метод, который вызывается при остановке Faust приложения.
        Здесь мы корректно отключаемся от ClickHouse.
        """
        logger.info("CHLifespanService: Попытка отключения от ClickHouse...")
        try:
            await clickhouse_client.disconnect()
            logger.info("CHLifespanService: Успешно отключено от ClickHouse.")
        except Exception as e:
            logger.error(
                f"CHLifespanService: Ошибка при отключении от ClickHouse: {e}",
                exc_info=True
            )
        finally:
            await super().stop()
