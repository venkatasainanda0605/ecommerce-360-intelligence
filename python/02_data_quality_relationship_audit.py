
from pathlib import Path
import pandas as pd

# -----------------------------------------
# 1. Locate project folders
# -----------------------------------------
project = Path(__file__).resolve().parent.parent
raw_folder = project / "data" / "raw"
reports_folder = project / "reports"

reports_folder.mkdir(parents=True, exist_ok=True)

# -----------------------------------------
# 2. Define our nine source files
# -----------------------------------------
files = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "categories": "product_category_name_translation.csv"
}

# Expected identifiers.
# Geolocation ZIP prefixes are NOT unique keys.
keys = {
    "orders": ["order_id"],
    "items": ["order_id", "order_item_id"],
    "customers": ["customer_id"],
    "payments": ["order_id", "payment_sequential"],
    "reviews": ["review_id"],
    "products": ["product_id"],
    "sellers": ["seller_id"],
    "categories": ["product_category_name"]
}

def is_blank(series):
    """Identify empty, whitespace-only, or null cells."""
    return (
        series.isna()
        | series.fillna("").str.strip().eq("")
    )

# -----------------------------------------
# 3. Profile every source file
# -----------------------------------------
tables = {}
missing_results = []
key_results = []
geolocation_prefixes = set()
geolocation_rows = 0

print("=== E-COMMERCE DATA QUALITY AUDIT ===")

for name, filename in files.items():
    path = raw_folder / filename

    if not path.is_file():
        raise FileNotFoundError(
            f"Missing file: {path}"
        )

    # Keep identifiers as strings.
    # This also preserves ZIP-code leading zeros.
    df = pd.read_csv(
        path,
        dtype="string",
        keep_default_na=False
    )

    print(f"\nChecking: {filename}")
    print("Rows:", len(df))
    print("Exact duplicate rows:", int(df.duplicated().sum()))

    # Missing values for every individual column
    for column in df.columns:
        missing_count = int(is_blank(df[column]).sum())

        missing_results.append({
            "table": name,
            "column": column,
            "missing_count": missing_count,
            "missing_percentage": round(
                100 * missing_count / len(df), 2
            )
        })

    # Check key uniqueness and completeness
    if name in keys:
        key_columns = keys[name]

        duplicate_keys = int(
            df.duplicated(subset=key_columns).sum()
        )

        blank_keys = int(
            pd.concat(
                [is_blank(df[c]) for c in key_columns],
                axis=1
            ).any(axis=1).sum()
        )

        key_results.append({
            "table": name,
            "key_columns": " + ".join(key_columns),
            "total_rows": len(df),
            "duplicate_key_rows": duplicate_keys,
            "rows_with_blank_keys": blank_keys
        })

    if name == "geolocation":
        geolocation_rows = len(df)
        prefix = df["geolocation_zip_code_prefix"]

        geolocation_prefixes = set(
            prefix.loc[~is_blank(prefix)]
        )

        # Keep only unique prefixes in memory.
        # We don't need the million-row geo table
        # for the following relationship checks.
        del df
    else:
        tables[name] = df

# -----------------------------------------
# 4. Validate relationships
# -----------------------------------------
# Format:
# child table, child key, parent table, parent key

relationships = [
    ("orders", "customer_id",
     "customers", "customer_id"),

    ("items", "order_id",
     "orders", "order_id"),

    ("items", "product_id",
     "products", "product_id"),

    ("items", "seller_id",
     "sellers", "seller_id"),

    ("payments", "order_id",
     "orders", "order_id"),

    ("reviews", "order_id",
     "orders", "order_id"),

    ("products", "product_category_name",
     "categories", "product_category_name"),

    ("customers", "customer_zip_code_prefix",
     "geolocation", "geolocation_zip_code_prefix"),

    ("sellers", "seller_zip_code_prefix",
     "geolocation", "geolocation_zip_code_prefix")
]

relationship_results = []

print("\n=== RELATIONSHIP VALIDATION ===")

for child, child_col, parent, parent_col in relationships:

    child_values = tables[child][child_col]
    blank = is_blank(child_values)

    if parent == "geolocation":
        parent_keys = geolocation_prefixes
    else:
        parent_values = tables[parent][parent_col]
        parent_keys = set(
            parent_values.loc[~is_blank(parent_values)]
        )

    # An unmatched nonblank key is an audit finding.
    unmatched = (
        ~blank
        & ~child_values.isin(parent_keys)
    )

    missing_key_count = int(blank.sum())
    unmatched_count = int(unmatched.sum())
    unmatched_unique = int(
        child_values.loc[unmatched].nunique()
    )

    print(
        f"{child}.{child_col} -> "
        f"{parent}.{parent_col}"
    )
    print("  Missing child keys:", missing_key_count)
    print("  Unmatched child rows:", unmatched_count)

    relationship_results.append({
        "child_table": child,
        "child_column": child_col,
        "parent_table": parent,
        "parent_column": parent_col,
        "missing_child_key_rows": missing_key_count,
        "unmatched_child_rows": unmatched_count,
        "unmatched_distinct_keys": unmatched_unique
    })

# -----------------------------------------
# 5. Measure one-to-many relationships
# -----------------------------------------
cardinality_results = []

print("\n=== ONE-TO-MANY RELATIONSHIPS ===")

for name in ["items", "payments", "reviews"]:
    counts = tables[name]["order_id"].value_counts()

    multiple = int((counts > 1).sum())
    maximum = int(counts.max())

    print(f"\n{name}")
    print("Orders represented:", len(counts))
    print("Orders with multiple rows:", multiple)
    print("Maximum rows for one order:", maximum)

    cardinality_results.append({
        "table": name,
        "orders_represented": len(counts),
        "orders_with_multiple_rows": multiple,
        "maximum_rows_per_order": maximum
    })

print("\n=== GEOLOCATION CHECK ===")
print("Geolocation rows:", geolocation_rows)
print("Distinct ZIP prefixes:", len(geolocation_prefixes))
print(
    "ZIP prefixes repeat:",
    geolocation_rows > len(geolocation_prefixes)
)

# -----------------------------------------
# 6. Review order statuses
# -----------------------------------------
status_summary = (
    tables["orders"]["order_status"]
    .value_counts(dropna=False)
    .rename_axis("order_status")
    .reset_index(name="order_count")
)

print("\n=== ORDER STATUS DISTRIBUTION ===")
print(status_summary.to_string(index=False))

# -----------------------------------------
# 7. Export the audit reports
# -----------------------------------------
missing_report = pd.DataFrame(missing_results)
key_report = pd.DataFrame(key_results)
relationship_report = pd.DataFrame(relationship_results)
cardinality_report = pd.DataFrame(cardinality_results)

missing_report = missing_report.sort_values(
    ["missing_count", "table"],
    ascending=[False, True]
)

outputs = {
    "missing_values_by_column.csv": missing_report,
    "key_validation.csv": key_report,
    "relationship_validation.csv": relationship_report,
    "relationship_cardinality.csv": cardinality_report,
    "order_status_summary.csv": status_summary
}

for filename, report in outputs.items():
    report.to_csv(
        reports_folder / filename,
        index=False
    )
    print("Saved:", filename)

print("\n=== TOP 15 MISSING-VALUE FIELDS ===")
print(missing_report.head(15).to_string(index=False))

print("\n=== KEY VALIDATION SUMMARY ===")
print(key_report.to_string(index=False))

print("\n=== AUDIT FINISHED ===")
print("Original CSV files were not modified.")
