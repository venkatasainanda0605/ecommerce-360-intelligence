
import pandas as pd
from pathlib import Path

# ----------------------------------------
# 1. Locate the project folders
# ----------------------------------------
project = Path(__file__).resolve().parent.parent

raw_folder = project / "data" / "raw"
reports_folder = project / "reports"

reports_folder.mkdir(parents=True, exist_ok=True)

# ----------------------------------------
# 2. List the expected CSV files
# ----------------------------------------
files = [
    "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv",
    "olist_customers_dataset.csv",
    "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv",
    "olist_sellers_dataset.csv",
    "olist_geolocation_dataset.csv",
    "product_category_name_translation.csv"
]

# ----------------------------------------
# 3. Verify all files are available
# ----------------------------------------
missing_files = [
    name for name in files
    if not (raw_folder / name).is_file()
]

if missing_files:
    raise FileNotFoundError(
        f"Missing dataset files: {missing_files}"
    )

# ----------------------------------------
# 4. Inspect every CSV
# ----------------------------------------
inventory = []

print("=== E-COMMERCE DATASET INVENTORY ===")

for filename in files:

    path = raw_folder / filename

    # Read all columns as text for the initial
    # inventory, preserving meaningful labels.
    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False
    )

    rows = len(df)
    columns = len(df.columns)

    # Count empty-string cells only.
    # More detailed missing-value checks come next.
    empty_cells = int((df == "").sum().sum())

    print(f"\nFile: {filename}")
    print("Rows:", rows)
    print("Columns:", columns)
    print("Empty cells:", empty_cells)
    print("Column names:", df.columns.tolist())

    inventory.append({
        "File": filename,
        "Rows": rows,
        "Columns": columns,
        "Empty_Cells": empty_cells
    })

# ----------------------------------------
# 5. Save the inventory report
# ----------------------------------------
inventory_df = pd.DataFrame(inventory)

inventory_df.to_csv(
    reports_folder / "dataset_inventory.csv",
    index=False
)

print("\n=== INVENTORY SUMMARY ===")
print(inventory_df.to_string(index=False))

# ----------------------------------------
# 6. Check key identifiers
# ----------------------------------------
orders = pd.read_csv(
    raw_folder / "olist_orders_dataset.csv",
    usecols=["order_id"],
    dtype=str
)

items = pd.read_csv(
    raw_folder / "olist_order_items_dataset.csv",
    usecols=["order_id", "order_item_id"],
    dtype=str
)

customers = pd.read_csv(
    raw_folder / "olist_customers_dataset.csv",
    usecols=["customer_id", "customer_unique_id"],
    dtype=str
)

print("\n=== IDENTIFIER CHECKS ===")

print(
    "Duplicate order IDs:",
    int(orders["order_id"].duplicated().sum())
)

print(
    "Duplicate order-item keys:",
    int(items.duplicated(
        ["order_id", "order_item_id"]
    ).sum())
)

print(
    "Unique customer IDs:",
    customers["customer_id"].nunique()
)

print(
    "Unique customer identities:",
    customers["customer_unique_id"].nunique()
)

print("\nDataset inventory completed successfully!")
