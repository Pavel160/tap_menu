from database.clickhouse import clickhouse_client

async def create_clickhouse_tables():
    """
    Создание таблиц в ClickHouse:
    """
    client = clickhouse_client

    await clickhouse_client.execute("""
            CREATE TABLE IF NOT EXISTS order_analytics_realtime
        (
            order_id UInt64,
            total_amount Float64,
            status String,
            timestamp DateTime64(6)
        )
        ENGINE = MergeTree
        ORDER BY (order_id, timestamp);
        """)

    await clickhouse_client.execute("""
        CREATE TABLE IF NOT EXISTS order_payments_realtime
        (
            order_id UInt64,
            total_amount Float64,
            status String,
            timestamp DateTime64(6)
        )
        ENGINE = MergeTree
        ORDER BY (order_id, timestamp);
        """)

    await clickhouse_client.execute("""
        CREATE TABLE IF NOT EXISTS analytics_menu_revenue_daily
        (
            dish_name String,
            total_revenue Float64,
            total_quantity UInt32,
            sale_date Date
        )
        ENGINE = MergeTree
        ORDER BY (sale_date, dish_name);
        """)
