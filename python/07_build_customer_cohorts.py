
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Change this filename if your existing Day 4
# SQLite database has a different name.
DB_PATH = ROOT / "data" / "ecommerce_analytics.db"

SQL_PATH = ROOT / "sql" / "05_customer_cohort_model.sql"

OUTPUT_DIR = ROOT / "data" / "powerbi"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

if not DB_PATH.exists():
    raise FileNotFoundError(
        f"Database not found: {DB_PATH}\n"
        "Use the actual SQLite database filename from Day 4."
    )

sql_script = SQL_PATH.read_text(encoding="utf-8")

with sqlite3.connect(DB_PATH) as conn:
    conn.executescript(sql_script)

    identity = pd.read_sql_query(
        "SELECT * FROM dim_customer_identity",
        conn
    )

    activity = pd.read_sql_query(
        "SELECT * FROM fact_customer_month_activity",
        conn
    )

    source_total = conn.execute(
        "SELECT COUNT(DISTINCT customer_unique_id) "
        "FROM dim_customer"
    ).fetchone()[0]

    cutoff = conn.execute(
        """
        SELECT DATE(
            MAX(purchase_date),
            'start of month',
            '-1 day'
        )
        FROM fact_orders
        """
    ).fetchone()[0]

# Identity validation
assert len(identity) == source_total
assert identity["customer_unique_id"].is_unique
assert activity.duplicated(
    ["customer_unique_id", "activity_month"]
).sum() == 0

# Every activity buyer must exist in the identity dimension
assert set(activity["customer_unique_id"]).issubset(
    set(identity["customer_unique_id"])
)

buyers = identity.loc[
    identity["delivered_order_count"] >= 1
]

one_time = int(
    (identity["delivered_order_count"] == 1).sum()
)

repeat = int(
    (identity["delivered_order_count"] >= 2).sum()
)

three_plus = int(
    (identity["delivered_order_count"] >= 3).sum()
)

assert len(buyers) == one_time + repeat
assert repeat == (
    int((identity["delivered_order_count"] == 2).sum())
    + three_plus
)

assert (
    activity["months_since_first"] >= 0
).all()

assert (
    activity["delivered_orders_in_month"] >= 1
).all()

# Every mature acquisition cohort must have M0 activity.
mature_buyers = buyers.loc[
    buyers["cohort_month"] <= cutoff
]

m0 = activity.loc[
    activity["months_since_first"] == 0,
    "customer_unique_id"
]

assert set(mature_buyers["customer_unique_id"]) == set(m0)

# Export the two analytical tables
identity.to_csv(
    OUTPUT_DIR / "dim_customer_identity.csv",
    index=False
)

activity.to_csv(
    OUTPUT_DIR / "fact_customer_month_activity.csv",
    index=False
)

print("\n=== CUSTOMER IDENTITY VALIDATION ===")
print(f"Unique customer identities: {len(identity):,}")
print(f"Delivered buyers: {len(buyers):,}")
print(f"One-time buyers: {one_time:,}")
print(f"Repeat buyers: {repeat:,}")
print(f"Buyers with 3+ delivered orders: {three_plus:,}")
print(f"Monthly activity rows: {len(activity):,}")
print(f"Last complete calendar date: {cutoff}")

print("\nAll cohort model assertions passed.")
print("Exported two customer analytics CSV files.")
