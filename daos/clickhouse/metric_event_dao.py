from typing import Any, Dict, List
from database.clickhouse import clickhouse_client


class MetricEventDAO:
    @staticmethod
    async def get_recent_orders(limit: int = 20) -> List[Dict[str, Any]]:
        """
        Возвращает последние заказы с актуальным статусом.
        Берём последнее событие по времени для каждого заказа.
        """
        query = f"""
        SELECT *
        FROM
        (
            SELECT
                order_id,
                total_amount,
                status,
                timestamp
            FROM order_analytics_realtime
            ORDER BY order_id, timestamp DESC
            LIMIT 1 BY order_id
        )
        WHERE status = 'Готовится'
        ORDER BY timestamp DESC
        LIMIT {limit}
                """
        return await clickhouse_client.query(query)

# SELECT
#     order_id,
#     total_amount,
#     status,
#     timestamp
# FROM
# (
#     SELECT *,
#     ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY timestamp DESC) as rn
#     FROM order_analytics_realtime
# )
# WHERE rn = 1
# AND status = 'Готовится'
# ORDER BY timestamp DESC
# LIMIT {limit}

    @staticmethod
    async def get_total_revenue(days: int = 10) -> List[Dict[str, Any]]:
        """
        Общая выручка по дням за последние 10 дней.
        Берём только оплаченные платежи.
        """
        query = f"""
        SELECT
            toDate(timestamp) AS sale_date,
            sum(total_amount) AS total_revenue
        FROM (
            SELECT *
            FROM order_payments_realtime
            ORDER BY order_id, timestamp DESC
            LIMIT 1 BY order_id
        ) AS latest_payments
        WHERE latest_payments.status = 'Оплачено'
          AND timestamp >= today() - {days}
        GROUP BY sale_date
        ORDER BY sale_date ASC
        """
        return await clickhouse_client.query(query)


# SELECT
#     toDate(timestamp) AS sale_date,
#     sum(total_amount) AS total_revenue
# FROM (
#     SELECT
#         *,
#         ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY timestamp DESC) AS rn
#     FROM order_payments_realtime
# ) AS t
# WHERE rn = 1
#   AND status = 'Оплачено'
#   AND timestamp >= today() - {days}
# GROUP BY sale_date
# ORDER BY sale_date ASC


    @staticmethod
    async def get_orders_count(days: int = 10) -> List[Dict[str, Any]]:
        """
        Возвращает количество оплаченных заказов по дням за последние 10 дней.
        """
        query = f"""
        SELECT
            toDate(timestamp) AS sale_date,
            countDistinct(order_id) AS orders_count
        FROM (
            SELECT *
            FROM order_payments_realtime
            ORDER BY order_id, timestamp DESC
            LIMIT 1 BY order_id
        ) AS latest_payments
        WHERE latest_payments.status = 'Оплачено'
          AND timestamp >= today() - {days}
        GROUP BY sale_date
        ORDER BY sale_date ASC
        """
        return await clickhouse_client.query(query)
