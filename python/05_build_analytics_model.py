
import sqlite3
from pathlib import Path

import pandas as pd

# ----------------------------------------
# 1. Project paths
# ----------------------------------------
project = Path(__file__).resolve().parent.parent

database = project / "data" / "ecommerce_analytics.db"
sql_file = project / "sql" / "02_build_star_schema.sql"
reports = project / "reports"

reports.mkdir(parents=True, exist_ok=True)

if not database.is_file():
    raise FileNotFoundError(database)

if not sql_file.is_file():
    raise FileNotFoundError(sql_file)

# ----------------------------------------
# 2. Connect and build the model
# ----------------------------------------
checks = []

with sqlite3.connect(database) as conn:

    conn.executescript(
        sql_file.read_text(encoding="utf-8")
    )

    print("=== ANALYTICAL TABLES CREATED ===")

    model_tables = [
        "fact_orders",
        "fact_order_items",
        "dim_customer",
        "dim_product",
        "dim_seller",
        "dim_date",
        "dim_order_status"
    ]

    def scalar(query):
        return conn.execute(query).fetchone()[0]

    for table in model_tables:
        count = scalar(
            f"SELECT COUNT(*) FROM {table}"
        )
        print(f"{table}: {count:,} rows")

    # ------------------------------------
    # 3. Reusable validation function
    # ------------------------------------
    def check(metric, actual, expected):

        passed = actual == expected

        checks.append({
            "Metric": metric,
            "Actual": actual,
            "Expected": expected,
            "Result": "PASS" if passed else "FAIL"
        })

    # ------------------------------------
    # 4. Validate business counts
    # ------------------------------------
    expected_counts = [
        ("Total orders",
         "COUNT(*)", 99441),

        ("Delivered orders",
         "SUM(is_delivered)", 96478),

        ("On-time eligible orders",
         "SUM(delivery_kpi_eligible)", 96470),

        ("On-time deliveries",
         "SUM(on_time_delivery)", 89936),

        ("Total payment records",
         "SUM(payment_entry_count)", 103886),

        ("Total review records",
         "SUM(review_record_count)", 99224),

        ("Total items",
         "SUM(item_count)", 112650)
    ]

    for metric, expression, expected in expected_counts:

        actual = scalar(
            f"SELECT {expression} FROM fact_orders"
        )

        check(metric, actual, expected)

    check(
        "Item fact row count",
        scalar("SELECT COUNT(*) FROM fact_order_items"),
        112650
    )

    check(
        "Unique order IDs",
        scalar("""
            SELECT COUNT(DISTINCT order_id)
            FROM fact_orders
        """),
        99441
    )

    # ------------------------------------
    # 5. Reconcile financial totals
    # ------------------------------------
    source_payments = scalar("""
        SELECT SUM(payment_value_cents)
        FROM stg_payments
    """)

    model_payments = scalar("""
        SELECT SUM(total_payment_cents)
        FROM fact_orders
    """)

    check(
        "Total payment cents",
        model_payments,
        source_payments
    )

    for column in ["price_cents", "freight_cents"]:

        source_total = scalar(f"""
            SELECT SUM({column})
            FROM stg_order_items
        """)

        model_total = scalar(f"""
            SELECT SUM({column})
            FROM fact_order_items
        """)

        check(
            f"Total {column}",
            model_total,
            source_total
        )

    # ------------------------------------
    # 6. Verify missing supporting records
    # ------------------------------------
    for column, expected in [
        ("item_count", 775),
        ("payment_entry_count", 1),
        ("review_record_count", 768)
    ]:

        count = scalar(f"""
            SELECT COUNT(*)
            FROM fact_orders
            WHERE {column} = 0
        """)

        check(
            f"Orders with zero {column}",
            count,
            expected
        )

    # ------------------------------------
    # 7. Validate dimension relationships
    # ------------------------------------
    relationships = [
        ("fact_orders", "customer_id",
         "dim_customer", "customer_id"),

        ("fact_order_items", "customer_id",
         "dim_customer", "customer_id"),

        ("fact_orders", "purchase_date",
         "dim_date", "calendar_date"),

        ("fact_order_items", "purchase_date",
         "dim_date", "calendar_date"),

        ("fact_orders", "order_status",
         "dim_order_status", "order_status"),

        ("fact_order_items", "order_status",
         "dim_order_status", "order_status"),

        ("fact_order_items", "product_id",
         "dim_product", "product_id"),

        ("fact_order_items", "seller_id",
         "dim_seller", "seller_id")
    ]

    for fact, fact_key, dimension, dim_key in relationships:

        unmatched = scalar(f"""
            SELECT COUNT(*)
            FROM {fact} AS f
            LEFT JOIN {dimension} AS d
                ON f.{fact_key} = d.{dim_key}
            WHERE d.{dim_key} IS NULL
        """)

        check(
            f"{fact}.{fact_key} relationship",
            unmatched,
            0
        )

# ----------------------------------------
# 8. Save validation results
# ----------------------------------------
validation = pd.DataFrame(checks)

validation.to_csv(
    reports / "model_validation.csv",
    index=False
)

print("\n=== MODEL VALIDATION ===")
print(validation.to_string(index=False))

if not validation["Result"].eq("PASS").all():
    raise ValueError(
        "Model validation failed. Review the report."
    )

print("\n=== MODEL VALIDATION SUCCESSFUL ===")
print("All reconciliation checks passed.")
