from aiochclient import ChClient
from aiohttp import ClientSession
from helpers.config import settings
from typing import List, Dict, Any, Optional

# Параметры из настроек
CLICKHOUSE_USER = settings.CLICKHOUSE_USER
CLICKHOUSE_PASSWORD = settings.CLICKHOUSE_PASSWORD
CLICKHOUSE_HOST = settings.CLICKHOUSE_HOST
CLICKHOUSE_PORT_HTTP = settings.CLICKHOUSE_PORT_HTTP
CLICKHOUSE_DB = settings.CLICKHOUSE_DB
CLICKHOUSE_URL = f"http://{CLICKHOUSE_HOST}:{CLICKHOUSE_PORT_HTTP}"


class ClickHouseClient:
    """
    Асинхронная обёртка над aiochclient для выполнения запросов к ClickHouse.
    Используется для чтения и записи аналитических данных.
    """

    def __init__(self):
        """
        Инициализирует сессию aiohttp и клиента ClickHouse.
        Важно: ClientSession должна быть создана в асинхронном контексте (например, в on_startup).
        Здесь мы создаем заглушку, которая будет заменена при старте приложения.
        """
        self.session: Optional[ClientSession] = None
        self.client: Optional[ChClient] = None

    async def connect(self):
        """
        Устанавливает асинхронное соединение с ClickHouse.
        Должен быть вызван при старте приложения.
        """
        if self.session is None or self.session.closed:
            self.session = ClientSession()
        self.client = ChClient(
            session=self.session,
            url=CLICKHOUSE_URL,
            user=CLICKHOUSE_USER,
            password=CLICKHOUSE_PASSWORD,
            database=CLICKHOUSE_DB
        )
        print(f"Успешное асинхронное подключение к ClickHouse")

    async def disconnect(self):
        """
        Закрывает асинхронное соединение с ClickHouse.
        Должен быть вызван при завершении работы приложения.
        """
        if self.session and not self.session.closed:
            await self.session.close()
            self.session = None
            self.client = None
            print("Асинхронное соединение с ClickHouse закрыто.")


    async def query(self, query: str, parameters: Optional[dict] = None) -> List[Dict[str, Any]]: 
        """ 
        Выполняет SELECT-запрос к ClickHouse и возвращает результат в виде списка словарей.
        """
        try:
            rows = await self.client.fetch(query, params=parameters or {})
            return rows

        except Exception as e:
            print(f"Ошибка при выполнении ClickHouse query: {query}. Параметры: {parameters}. Ошибка: {e}") 
            raise

    async def execute(self, command: str, parameters: Optional[dict] = None):
        """
        Выполняет команду INSERT, или другие команды (без возврата данных).
        """
        try:
            await self.client.execute(command, params=parameters or {})
        except Exception as e:
            print(f"Ошибка при выполнении ClickHouse execute: {command}. Параметры: {parameters}. Ошибка: {e}")
            raise

    async def insert(self, table: str, data: List[Dict[str, Any]]):
        """
        Выполняет массовую вставку данных в ClickHouse.
        """
        if not data:
            return

        try:
            columns_to_insert = list(data[0].keys())
            columns_str = ", ".join(columns_to_insert)

            # Формируем список кортежей для вставки
            values_list = [tuple(row[col] for col in columns_to_insert) for row in data]

            # Формируем запрос
            query = f"INSERT INTO {table} ({columns_str}) VALUES"

            await self.client.execute(query, *values_list)

        except Exception as e:
            print(f"Ошибка при массовой вставке в ClickHouse таблицу {table}. Ошибка: {e}")
            raise

# Глобальный экземпляр клиента, доступный по импорту
clickhouse_client = ClickHouseClient()
