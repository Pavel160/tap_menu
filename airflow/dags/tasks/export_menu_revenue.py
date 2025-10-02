import asyncio
from datetime import datetime, timedelta, date
from typing import List, Dict, Any
from sqlalchemy import select, func
from app.models.menu_model import Menu
from app.models.order_model import Order
from app.models.order_item_model import OrderItem
from app.models.payment_model import Payment
from database.postgres import postgres_client
from database.clickhouse import clickhouse_client

async def extract_order_items(target_date: date) -> List[Dict[str, Any]]:
    """Извлекает позиции заказов с агрегированной суммой и количеством за указанный день."""
    async for session in postgres_client.get_session():
        query = (
            select(
                Menu.dish_name,
                func.sum(OrderItem.quantity * OrderItem.price).label("total_revenue"),
                func.sum(OrderItem.quantity).label("total_quantity")
            )
            .join(OrderItem, Menu.id == OrderItem.menu_id)
            .join(Order, OrderItem.order_id == Order.id)
            .join(Payment, Payment.order_id == Order.id)
            .where(
                func.date(Order.created_at) == target_date,
                Payment.status == "paid"
            )
            .group_by(Menu.dish_name)
            .order_by(func.sum(OrderItem.quantity * OrderItem.price).desc())
        )

        result = await session.execute(query)
        rows = [
            {
                "dish_name": row.dish_name,
                "total_revenue": float(row.total_revenue),
                "total_quantity": int(row.total_quantity),
                "sale_date": target_date
            }
            for row in result
        ]
        return rows

async def load_order_items_to_clickhouse(rows: List[Dict[str, Any]], target_date: date):
    """Загружает агрегированные данные по продажам в ClickHouse."""
    if not rows:
        print(f"No data for {target_date}")
        return f"No data for {target_date}"

    await clickhouse_client.insert("analytics_menu_revenue_daily", rows)
    print(f"Успешно загружено {len(rows)} строк за {target_date}")
    return f"Inserted {len(rows)} rows for {target_date}"

async def etl_order_items_to_clickhouse():
    # Подключаемся к Postgres
    await postgres_client.connect()
    # Подключаемся к ClickHouse
    await clickhouse_client.connect()

    try:
        target_date = (datetime.now() - timedelta(days=1)).date()
        data = await extract_order_items(target_date)
        result = await load_order_items_to_clickhouse(data, target_date)
        return result

    finally:
        await postgres_client.disconnect()
        await clickhouse_client.disconnect()


def run_etl_order_items_to_clickhouse():
    return asyncio.run(etl_order_items_to_clickhouse())
