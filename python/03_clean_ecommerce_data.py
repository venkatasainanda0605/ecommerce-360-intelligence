
from pathlib import Path
import pandas as pd

# ----------------------------------------
# 1. Project paths
# ----------------------------------------
project = Path(__file__).resolve().parent.parent
raw = project / "data" / "raw"
processed = project / "data" / "processed"
reports = project / "reports"

processed.mkdir(parents=True, exist_ok=True)
reports.mkdir(parents=True, exist_ok=True)

# ----------------------------------------
# 2. Reusable loading function
# ----------------------------------------
def load_csv(filename):
    df = pd.read_csv(
        raw / filename,
        dtype="string",
        keep_default_na=False
    )

    # Convert blank cells to missing values
    return df.replace(
        r"^\s*$",
        pd.NA,
        regex=True
    )

orders = load_csv("olist_orders_dataset.csv")
items = load_csv("olist_order_items_dataset.csv")
customers = load_csv("olist_customers_dataset.csv")
payments = load_csv("olist_order_payments_dataset.csv")
reviews = load_csv("olist_order_reviews_dataset.csv")
products = load_csv("olist_products_dataset.csv")
sellers = load_csv("olist_sellers_dataset.csv")
categories = load_csv(
    "product_category_name_translation.csv"
)

# ----------------------------------------
# 3. Validate identifiers
# ----------------------------------------
def validate_key(df, columns, name):
    if df[columns].isna().any().any():
        raise ValueError(f"{name}: missing key values")

    if df.duplicated(columns).any():
        raise ValueError(f"{name}: duplicate keys")

validate_key(orders, ["order_id"], "Orders")

validate_key(
    items,
    ["order_id", "order_item_id"],
    "Order items"
)

validate_key(customers, ["customer_id"], "Customers")

validate_key(
    payments,
    ["order_id", "payment_sequential"],
    "Payments"
)

validate_key(products, ["product_id"], "Products")
validate_key(sellers, ["seller_id"], "Sellers")

validate_key(
    categories,
    ["product_category_name"],
    "Categories"
)

print("Core identifier checks passed.")

# ----------------------------------------
# 4. Convert date and numeric columns
# ----------------------------------------
def convert_dates(df, columns):
    for column in columns:
        original = df[column]

        converted = pd.to_datetime(
            original,
            format="%Y-%m-%d %H:%M:%S",
            errors="coerce"
        )

        invalid = original.notna() & converted.isna()

        if invalid.any():
            raise ValueError(
                f"{column}: invalid date values"
            )

        df[column] = converted


def convert_numbers(df, columns):
    for column in columns:
        original = df[column]

        converted = pd.to_numeric(
            original,
            errors="coerce"
        )

        invalid = original.notna() & converted.isna()

        if invalid.any():
            raise ValueError(
                f"{column}: invalid numeric values"
            )

        df[column] = converted


convert_dates(orders, [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date"
])

convert_dates(items, ["shipping_limit_date"])

convert_dates(reviews, [
    "review_creation_date",
    "review_answer_timestamp"
])

convert_numbers(items, [
    "order_item_id",
    "price",
    "freight_value"
])

convert_numbers(payments, [
    "payment_sequential",
    "payment_installments",
    "payment_value"
])

convert_numbers(reviews, ["review_score"])

convert_numbers(products, [
    "product_name_lenght",
    "product_description_lenght",
    "product_photos_qty",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
])

# Validate monetary values
for df, columns in [
    (items, ["price", "freight_value"]),
    (payments, ["payment_value"])
]:
    for column in columns:
        if df[column].isna().any():
            raise ValueError(
                f"{column}: missing monetary values"
            )

        if df[column].lt(0).any():
            raise ValueError(
                f"{column}: negative monetary values"
            )

print("Date and monetary value checks passed.")

# ----------------------------------------
# 5. Create order reporting fields
# ----------------------------------------
orders["purchase_date"] = (
    orders["order_purchase_timestamp"].dt.date
)

orders["is_delivered"] = (
    orders["order_status"] == "delivered"
).astype(int)

orders["is_canceled"] = (
    orders["order_status"] == "canceled"
).astype(int)

# ----------------------------------------
# 6. Validate delivery duration
# ----------------------------------------
purchase = orders["order_purchase_timestamp"]
actual = orders["order_delivered_customer_date"]
estimated = orders["order_estimated_delivery_date"]

delivered = orders["is_delivered"].eq(1)

valid_delivery = (
    delivered
    & purchase.notna()
    & actual.notna()
    & actual.ge(purchase)
)

orders["valid_delivery_duration"] = (
    valid_delivery.astype(int)
)

# Calculate elapsed days, including fractions
orders["delivery_days"] = (
    (actual - purchase)
    .dt.total_seconds()
    .div(86400)
    .where(valid_delivery)
)

# Estimated delivery is a calendar date
valid_on_time = (
    valid_delivery
    & estimated.notna()
    & estimated.dt.normalize().ge(
        purchase.dt.normalize()
    )
)

orders["delivery_kpi_eligible"] = (
    valid_on_time.astype(int)
)

# Keep ineligible orders blank, not zero
orders["on_time_delivery"] = pd.Series(
    pd.NA,
    index=orders.index,
    dtype="Int64"
)

orders.loc[
    valid_on_time,
    "on_time_delivery"
] = (
    actual.loc[valid_on_time].dt.normalize()
    <= estimated.loc[valid_on_time].dt.normalize()
).astype(int)

# ----------------------------------------
# 7. Clean product category labels
# ----------------------------------------
translation = categories.set_index(
    "product_category_name"
)["product_category_name_english"]

products["category_english"] = (
    products["product_category_name"]
    .map(translation)
)

missing_category = (
    products["product_category_name"].isna()
)

untranslated = (
    ~missing_category
    & products["category_english"].isna()
)

products["category_reporting"] = (
    products["category_english"]
    .fillna(products["product_category_name"])
    .fillna("Unknown Category")
)

products["category_translation_status"] = "Translated"

products.loc[
    missing_category,
    "category_translation_status"
] = "Missing category"

products.loc[
    untranslated,
    "category_translation_status"
] = "Untranslated"

# ----------------------------------------
# 8. Preserve and validate review records
# ----------------------------------------
duplicate_review_ids = int(
    reviews["review_id"].duplicated().sum()
)

duplicate_review_order_pairs = int(
    reviews.duplicated(
        ["review_id", "order_id"]
    ).sum()
)

exact_review_duplicates = int(
    reviews.duplicated().sum()
)

# Do not assume review_id is a primary key
reviews.insert(
    0,
    "review_row_id",
    range(1, len(reviews) + 1)
)

reviews["valid_review_score"] = (
    reviews["review_score"]
    .isin([1, 2, 3, 4, 5])
    .astype(int)
)

# ----------------------------------------
# 9. Preserve ZIP prefixes as text
# ----------------------------------------
customers["customer_zip_code_prefix"] = (
    customers["customer_zip_code_prefix"]
    .str.zfill(5)
)

sellers["seller_zip_code_prefix"] = (
    sellers["seller_zip_code_prefix"]
    .str.zfill(5)
)

# ----------------------------------------
# 10. Create item-level monetary field
# ----------------------------------------
items["item_value_with_freight"] = (
    items["price"] + items["freight_value"]
)

# ----------------------------------------
# 11. Check final core relationships
# ----------------------------------------
def validate_reference(child, child_col,
                       parent, parent_col):

    invalid = (
        child[child_col].isna()
        | ~child[child_col].isin(
            parent[parent_col]
        )
    )

    if invalid.any():
        raise ValueError(
            f"Unmatched reference: {child_col}"
        )

validate_reference(
    orders, "customer_id",
    customers, "customer_id"
)

validate_reference(
    items, "order_id",
    orders, "order_id"
)

validate_reference(
    items, "product_id",
    products, "product_id"
)

validate_reference(
    items, "seller_id",
    sellers, "seller_id"
)

validate_reference(
    payments, "order_id",
    orders, "order_id"
)

validate_reference(
    reviews, "order_id",
    orders, "order_id"
)

# ----------------------------------------
# 12. Validate expected source row counts
# ----------------------------------------
tables = {
    "orders_clean": (orders, 99441),
    "order_items_clean": (items, 112650),
    "customers_clean": (customers, 99441),
    "payments_clean": (payments, 103886),
    "reviews_clean": (reviews, 99224),
    "products_clean": (products, 32951),
    "sellers_clean": (sellers, 3095),
    "categories_clean": (categories, 71)
}

for name, (df, expected_rows) in tables.items():
    assert len(df) == expected_rows, (
        f"{name}: unexpected row count"
    )

# ----------------------------------------
# 13. Generate cleaning summary
# ----------------------------------------
summary = pd.DataFrame({
    "Metric": [
        "Total orders",
        "Delivered orders",
        "Orders with valid delivery duration",
        "Orders eligible for on-time KPI",
        "On-time deliveries",
        "Delivered orders without valid duration",
        "Orders with no item records",
        "Orders with no payment records",
        "Orders with no review records",
        "Missing product categories",
        "Untranslated product categories",
        "Repeated review ID occurrences",
        "Repeated review-order pairs",
        "Exact duplicate review rows",
        "Invalid or missing review scores"
    ],
    "Value": [
        len(orders),
        int(delivered.sum()),
        int(valid_delivery.sum()),
        int(valid_on_time.sum()),
        int(orders["on_time_delivery"].sum()),
        int((delivered & ~valid_delivery).sum()),
        int(
            (~orders["order_id"].isin(items["order_id"])).sum()
        ),
        int(
            (~orders["order_id"].isin(payments["order_id"])).sum()
        ),
        int(
            (~orders["order_id"].isin(reviews["order_id"])).sum()
        ),
        int(missing_category.sum()),
        int(untranslated.sum()),
        duplicate_review_ids,
        duplicate_review_order_pairs,
        exact_review_duplicates,
        int((reviews["valid_review_score"] == 0).sum())
    ]
})

# ----------------------------------------
# 14. Save cleaned tables and summary
# ----------------------------------------
for name, (df, expected_rows) in tables.items():
    df.to_csv(
        processed / f"{name}.csv",
        index=False
    )

    print(f"Saved {name}.csv: {len(df)} rows")

summary.to_csv(
    reports / "cleaning_summary.csv",
    index=False
)

print("\n=== E-COMMERCE CLEANING SUMMARY ===")
print(summary.to_string(index=False))

print("\n=== CLEANING SUCCESSFUL ===")
print("All original source files remain unchanged.")
