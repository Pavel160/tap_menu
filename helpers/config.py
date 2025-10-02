from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # PostgreSQL
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    POSTGRES_DB: str
    POSTGRES_URL: str
    POSTGRES_URL_SYNC: str

        # Redis
    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_URL: str

    # Cache
    CACHE_PAYMENT_TTL: int
    CACHE_MENU_TTL: int
    CACHE_ORDER_TTL: int
    CACHE_ORDER_ITEM_TTL: int
    CACHE_DEFAULT_TTL: int

    # Kafka
    KAFKA_BROKER: str

    # ClickHouse
    CLICKHOUSE_USER: str
    CLICKHOUSE_PASSWORD: str
    CLICKHOUSE_HOST: str
    CLICKHOUSE_PORT_HTTP: int
    CLICKHOUSE_PORT_NATIVE: int
    CLICKHOUSE_DB: str
    CLICKHOUSE_URL: str

    # Airflow
    AIRFLOW_UID: int
    AIRFLOW_GID: int
    FERNET_KEY: str
    AIRFLOW__DATABASE__SQL_ALCHEMY_CONN: str

    # Настройки пользователя контейнера
    UID: int
    GID: int


settings = Settings()
