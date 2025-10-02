from database.clickhouse import clickhouse_client


class AnalyticsDAO:

    @staticmethod
    async def get_top_dishes_by_revenue(limit: int = 10) -> list[dict]:
        """ТОП-10 блюд по выручке за всё время."""
        query = f"""
        SELECT dish_name, SUM(total_revenue) AS total_revenue
        FROM analytics_menu_revenue_daily
        GROUP BY dish_name
        ORDER BY total_revenue DESC
        LIMIT {limit}
        """
        return await clickhouse_client.query(query)

    @staticmethod
    async def get_top_dishes_by_quantity(limit: int = 10) -> list[dict]:
        """ТОП-10 блюд по количеству проданных единиц."""
        query = f"""
        SELECT dish_name, SUM(total_quantity) AS total_quantity
        FROM analytics_menu_revenue_daily
        GROUP BY dish_name
        ORDER BY total_quantity DESC
        LIMIT {limit}
        """
        return await clickhouse_client.query(query)

    @staticmethod
    async def get_daily_revenue_trend(limit: int = 7) -> list[dict]:
        """Динамика общей выручки по дням (по умолчанию за последние 7 дней)."""
        query = f"""
        SELECT sale_date, SUM(total_revenue) AS total_revenue
        FROM analytics_menu_revenue_daily
        GROUP BY sale_date
        ORDER BY sale_date DESC
        LIMIT {limit}
        """
        return await clickhouse_client.query(query)

    @staticmethod
    async def get_daily_quantity_trend(limit: int = 7) -> list[dict]:
        """Динамика количества проданных позиций по дням."""
        query = f"""
        SELECT sale_date, SUM(total_quantity) AS total_quantity
        FROM analytics_menu_revenue_daily
        GROUP BY sale_date
        ORDER BY sale_date DESC
        LIMIT {limit}
        """
        return await clickhouse_client.query(query)

    @staticmethod
    async def get_average_revenue_per_dish() -> list[dict]:
        """Средняя выручка по каждому блюду."""
        query = """
        SELECT dish_name, AVG(total_revenue) AS avg_revenue
        FROM analytics_menu_revenue_daily
        GROUP BY dish_name
        ORDER BY avg_revenue DESC
        """
        return await clickhouse_client.query(query)

    @staticmethod
    async def get_best_selling_dish_by_day(limit: int = 7) -> list[dict]:
        """Самое популярное блюдо по каждому дню (за последние 7 дней)."""
        query = f"""
        SELECT sale_date, dish_name, total_quantity
        FROM analytics_menu_revenue_daily
        WHERE (sale_date, total_quantity) IN (
            SELECT sale_date, MAX(total_quantity)
            FROM analytics_menu_revenue_daily
            GROUP BY sale_date
        )
        ORDER BY sale_date DESC
        LIMIT {limit}
        """
        return await clickhouse_client.query(query)
