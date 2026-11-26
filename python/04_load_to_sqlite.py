
import sqlite3
from decimal import Decimal
from pathlib import Path

import pandas as pd

# ----------------------------------------
# 1. Project paths
# ----------------------------------------
project = Path(__file__).resolve().parent.parent
processed = project / "data" / "processed"
database = project / "data" / "ecommerce_analytics.db"

# ----------------------------------------
# 2. Cleaned files and SQLite table names
# ----------------------------------------
files = {
    "stg_orders": "orders_clean.csv",
    "stg_order_items": "order_items_clean.csv",
    "stg_customers": "customers_clean.csv",
    "stg_payments": "payments_clean.csv",
    "stg_reviews": "reviews_clean.csv",
    "stg_products": "products_clean.csv",
    "stg_sellers": "sellers_clean.csv",
    "stg_categories": "categories_clean.csv"
}

# Integer columns required for analysis
integer_columns = {
    "stg_orders": [
        "is_delivered",
        "is_canceled",
        "valid_delivery_duration",
        "delivery_kpi_eligible",
        "on_time_delivery"
    ],
    "stg_order_items": ["order_item_id"],
    "stg_payments": [
        "payment_sequential",
        "payment_installments"
    ],
    "stg_reviews": [
        "review_row_id",
        "review_score",
        "valid_review_score"
    ]
}

# ----------------------------------------
# 3. Convert currency to integer cents
# ----------------------------------------
def to_cents(value):
    amount = Decimal(str(value))
    cents = amount * 100

    if not cents.is_finite():
        raise ValueError(f"Invalid amount: {value}")

    if cents != cents.to_integral_value():
        raise ValueError(
            f"More than two decimal places: {value}"
        )

    if cents < 0:
        raise ValueError(f"Negative amount: {value}")

    return int(cents)

# ----------------------------------------
# 4. Load the staging tables
# ----------------------------------------
with sqlite3.connect(database) as conn:

    for table, filename in files.items():

        path = processed / filename

        if not path.is_file():
            raise FileNotFoundError(path)

        df = pd.read_csv(
            path,
            dtype="string",
            keep_default_na=False,
            na_values=[""]
        )

        # Convert selected fields to integers
        for column in integer_columns.get(table, []):
            df[column] = pd.to_numeric(
                df[column],
                errors="raise"
            ).astype("Int64")

        # Delivery duration must be numeric
        if table == "stg_orders":
            df["delivery_days"] = pd.to_numeric(
                df["delivery_days"],
                errors="raise"
            )

        # Convert product prices and freight
        if table == "stg_order_items":
            df["price_cents"] = (
                df["price"].map(to_cents)
            )

            df["freight_cents"] = (
                df["freight_value"].map(to_cents)
            )

        # Convert payment values
        if table == "stg_payments":
            df["payment_value_cents"] = (
                df["payment_value"].map(to_cents)
            )

        # Write cleaned records into SQLite
        df.to_sql(
            table,
            conn,
            if_exists="replace",
            index=False,
            chunksize=5000
        )

        # Verify that no records were lost
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        assert count == len(df), (
            f"{table}: row count mismatch"
        )

        print(f"Loaded {table}: {count:,} rows")

    # Add useful indexes
    conn.executescript("""
        CREATE UNIQUE INDEX idx_stg_orders_id
        ON stg_orders(order_id);

        CREATE UNIQUE INDEX idx_stg_customer_id
        ON stg_customers(customer_id);

        CREATE UNIQUE INDEX idx_stg_product_id
        ON stg_products(product_id);

        CREATE UNIQUE INDEX idx_stg_seller_id
        ON stg_sellers(seller_id);

        CREATE UNIQUE INDEX idx_stg_items_key
        ON stg_order_items(order_id, order_item_id);

        CREATE INDEX idx_stg_payment_order
        ON stg_payments(order_id);

        CREATE INDEX idx_stg_review_order
        ON stg_reviews(order_id);
    """)

print("\n=== DATABASE CREATED SUCCESSFULLY ===")
print("Database:", database)
