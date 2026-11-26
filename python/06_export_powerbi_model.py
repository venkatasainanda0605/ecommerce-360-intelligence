
import csv
import sqlite3
from pathlib import Path

# ----------------------------------------
# 1. Project paths
# ----------------------------------------
project = Path(__file__).resolve().parent.parent

database = project / "data" / "ecommerce_analytics.db"
dashboard = project / "data" / "dashboard"

dashboard.mkdir(parents=True, exist_ok=True)

if not database.is_file():
    raise FileNotFoundError(database)

# ----------------------------------------
# 2. Tables and expected row counts
# ----------------------------------------
tables = {
    "fact_orders": 99441,
    "fact_order_items": 112650,
    "dim_customer": 99441,
    "dim_product": 32951,
    "dim_seller": 3095,
    "dim_date": 1096,
    "dim_order_status": 8
}

# ----------------------------------------
# 3. Export tables to CSV
# ----------------------------------------
with sqlite3.connect(database) as conn:

    print("=== POWER BI MODEL EXPORT ===")

    for table, expected_rows in tables.items():

        cursor = conn.execute(
            f"SELECT * FROM {table}"
        )

        columns = [
            description[0]
            for description in cursor.description
        ]

        output = dashboard / f"{table}.csv"

        row_count = 0

        with output.open(
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.writer(file)
            writer.writerow(columns)

            for row in cursor:
                writer.writerow(row)
                row_count += 1

        if row_count != expected_rows:
            raise ValueError(
                f"{table}: unexpected row count"
            )

        print(
            f"Exported {table}.csv: "
            f"{row_count:,} rows"
        )

    # ------------------------------------
    # 4. Print dashboard reference KPIs
    # ------------------------------------
    print("\n=== SQL REFERENCE KPIs ===")

    order_kpis = conn.execute("""
        SELECT
            COUNT(*) AS total_orders,

            SUM(is_delivered)
                AS delivered_orders,

            SUM(is_canceled)
                AS canceled_orders,

            SUM(delivery_kpi_eligible)
                AS eligible_deliveries,

            SUM(on_time_delivery)
                AS on_time_deliveries,

            ROUND(AVG(delivery_days), 4)
                AS average_delivery_days,

            ROUND(AVG(average_review_score), 4)
                AS average_order_review_score,

            SUM(total_payment_cents) / 100.0
                AS recorded_payments_brl

        FROM fact_orders
    """)

    columns = [c[0] for c in order_kpis.description]

    for name, value in zip(
        columns, order_kpis.fetchone()
    ):
        print(f"{name}: {value}")

    delivered_sales = conn.execute("""
        SELECT
            SUM(price_cents) / 100.0
                AS delivered_merchandise_brl,

            COUNT(DISTINCT order_id)
                AS delivered_orders_with_items

        FROM fact_order_items

        WHERE is_delivered = 1
    """)

    columns = [
        c[0] for c in delivered_sales.description
    ]

    for name, value in zip(
        columns, delivered_sales.fetchone()
    ):
        print(f"{name}: {value}")

print("\n=== POWER BI EXPORT SUCCESSFUL ===")
