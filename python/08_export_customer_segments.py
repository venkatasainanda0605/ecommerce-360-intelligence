
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# Use your actual existing SQLite database filename.
DB_PATH = ROOT / "data" / "ecommerce_analytics.db"

# Use the folder containing your existing Power BI exports.
OUTPUT_DIR = ROOT / "data" / "powerbi"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

if not DB_PATH.exists():
    raise FileNotFoundError(DB_PATH)

with sqlite3.connect(DB_PATH) as conn:
    df = pd.read_sql_query(
        "SELECT * FROM dim_customer_segment",
        conn
    )

assert len(df) == 96096
assert df["customer_unique_id"].is_unique
assert df["customer_unique_id"].notna().all()

assert df["delivered_merchandise_cents"].sum() == 1322149811

assert (
    df.groupby("frequency_segment").size().sum()
    == len(df)
)

output_path = OUTPUT_DIR / "dim_customer_segment.csv"

df.to_csv(output_path, index=False)

print("=== CUSTOMER SEGMENT EXPORT ===")
print(f"Rows exported: {len(df):,}")
print(f"File: {output_path}")

print("\nFrequency segments:")
print(df["frequency_segment"].value_counts())

print("\nValue segments:")
print(df["value_segment"].value_counts())

print("\nExport and validation successful.")
