"""
Airflow DAG: ежедневная выгрузка выручки по блюдам из PostgreSQL в ClickHouse
"""
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from tasks.export_menu_revenue import run_etl_order_items_to_clickhouse

# Общие параметры для тасков
default_args = {
    "owner": "airflow",
    "retries": 2,
    "retry_delay": timedelta(minutes=5)
}

with DAG(
    dag_id="analytics_daily_menu_revenue",
    default_args=default_args,
    description="Ежедневная выгрузка выручки по блюдам (Postgres → ClickHouse)",
    schedule_interval="0 1 * * *",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["analytics", "menu_revenue"],
) as dag:

    export_menu_revenue_task = PythonOperator(
        task_id="export_menu_revenue",
        python_callable=run_etl_order_items_to_clickhouse,
    )

    export_menu_revenue_task
