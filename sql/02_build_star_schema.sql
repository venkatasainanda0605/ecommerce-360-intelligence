
-- =========================================
-- E-COMMERCE 360: ANALYTICAL DATA MODEL
-- =========================================

-- Remove existing generated tables
-- so this script can be rerun.

DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_seller;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_order_status;

-- =========================================
-- 1. CUSTOMER DIMENSION
-- =========================================

CREATE TABLE dim_customer AS
SELECT
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix,
    customer_city,
    customer_state,
    'Brazil' AS customer_country
FROM stg_customers;

CREATE UNIQUE INDEX idx_dim_customer
ON dim_customer(customer_id);

-- =========================================
-- 2. PRODUCT DIMENSION
-- =========================================

CREATE TABLE dim_product AS
SELECT
    product_id,
    product_category_name,
    category_english,
    category_reporting,
    category_translation_status
FROM stg_products;

CREATE UNIQUE INDEX idx_dim_product
ON dim_product(product_id);

-- =========================================
-- 3. SELLER DIMENSION
-- =========================================

CREATE TABLE dim_seller AS
SELECT
    seller_id,
    seller_zip_code_prefix,
    seller_city,
    seller_state
FROM stg_sellers;

CREATE UNIQUE INDEX idx_dim_seller
ON dim_seller(seller_id);

-- =========================================
-- 4. ORDER STATUS DIMENSION
-- =========================================

CREATE TABLE dim_order_status AS
SELECT DISTINCT
    order_status
FROM stg_orders;

CREATE UNIQUE INDEX idx_dim_status
ON dim_order_status(order_status);

-- =========================================
-- 5. DATE DIMENSION
-- =========================================

CREATE TABLE dim_date AS

WITH RECURSIVE dates(calendar_date) AS (

    SELECT DATE(
        MIN(purchase_date),
        'start of year'
    )
    FROM stg_orders

    UNION ALL

    SELECT DATE(calendar_date, '+1 day')
    FROM dates
    WHERE calendar_date < (
        SELECT DATE(
            MAX(purchase_date),
            'start of year',
            '+1 year',
            '-1 day'
        )
        FROM stg_orders
    )
)

SELECT
    calendar_date,

    CAST(
        STRFTIME('%Y', calendar_date)
        AS INTEGER
    ) AS year,

    CAST(
        STRFTIME('%m', calendar_date)
        AS INTEGER
    ) AS month_number,

    STRFTIME('%Y-%m', calendar_date)
        AS year_month,

    CAST(
        STRFTIME('%Y%m', calendar_date)
        AS INTEGER
    ) AS year_month_sort

FROM dates;

CREATE UNIQUE INDEX idx_dim_date
ON dim_date(calendar_date);

-- =========================================
-- 6. ORDER-LEVEL FACT TABLE
-- =========================================

CREATE TABLE fact_orders AS

WITH payment_summary AS (

    SELECT
        order_id,
        COUNT(*) AS payment_entry_count,
        SUM(payment_value_cents)
            AS total_payment_cents
    FROM stg_payments
    GROUP BY order_id

),

review_summary AS (

    SELECT
        order_id,
        COUNT(*) AS review_record_count,
        SUM(valid_review_score)
            AS valid_review_count,

        AVG(
            CASE
                WHEN valid_review_score = 1
                THEN review_score
            END
        ) AS average_review_score

    FROM stg_reviews
    GROUP BY order_id

),

item_summary AS (

    SELECT
        order_id,
        COUNT(*) AS item_count
    FROM stg_order_items
    GROUP BY order_id

)

SELECT
    o.order_id,
    o.customer_id,
    o.order_status,
    o.purchase_date,

    o.order_purchase_timestamp,
    o.order_approved_at,
    o.order_delivered_carrier_date,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date,

    o.is_delivered,
    o.is_canceled,
    o.valid_delivery_duration,
    o.delivery_days,
    o.delivery_kpi_eligible,
    o.on_time_delivery,

    COALESCE(i.item_count, 0)
        AS item_count,

    COALESCE(p.payment_entry_count, 0)
        AS payment_entry_count,

    p.total_payment_cents,

    COALESCE(r.review_record_count, 0)
        AS review_record_count,

    COALESCE(r.valid_review_count, 0)
        AS valid_review_count,

    r.average_review_score

FROM stg_orders AS o

LEFT JOIN payment_summary AS p
    ON o.order_id = p.order_id

LEFT JOIN review_summary AS r
    ON o.order_id = r.order_id

LEFT JOIN item_summary AS i
    ON o.order_id = i.order_id;

CREATE UNIQUE INDEX idx_fact_orders
ON fact_orders(order_id);

-- =========================================
-- 7. ORDER-ITEM FACT TABLE
-- =========================================

CREATE TABLE fact_order_items AS

SELECT
    i.order_id,
    i.order_item_id,
    i.product_id,
    i.seller_id,

    o.customer_id,
    o.purchase_date,
    o.order_status,
    o.is_delivered,

    i.shipping_limit_date,

    i.price_cents,
    i.freight_cents,

    i.price_cents + i.freight_cents
        AS item_value_with_freight_cents

FROM stg_order_items AS i

INNER JOIN stg_orders AS o
    ON i.order_id = o.order_id;

CREATE UNIQUE INDEX idx_fact_item_key
ON fact_order_items(order_id, order_item_id);
