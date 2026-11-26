DROP TABLE IF EXISTS fact_customer_month_activity;
DROP TABLE IF EXISTS dim_customer_identity;

CREATE TABLE dim_customer_identity AS
WITH all_identities AS (
    SELECT DISTINCT
        customer_unique_id
    FROM dim_customer
    WHERE customer_unique_id IS NOT NULL
      AND TRIM(customer_unique_id) <> ''
),

delivered_orders AS (
    SELECT
        c.customer_unique_id,
        c.customer_state,
        o.order_id,
        DATE(o.purchase_date) AS purchase_date
    FROM fact_orders o
    JOIN dim_customer c
        ON o.customer_id = c.customer_id
    WHERE o.is_delivered = 1
      AND o.purchase_date IS NOT NULL
),

delivered_summary AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS delivered_order_count,
        MIN(purchase_date) AS first_delivered_purchase_date,
        MAX(purchase_date) AS last_delivered_purchase_date
    FROM delivered_orders
    GROUP BY customer_unique_id
),

first_order_ranked AS (
    SELECT
        customer_unique_id,
        customer_state,
        ROW_NUMBER() OVER (
            PARTITION BY customer_unique_id
            ORDER BY purchase_date, order_id
        ) AS rn
    FROM delivered_orders
)

SELECT
    a.customer_unique_id,

    COALESCE(
        s.delivered_order_count,
        0
    ) AS delivered_order_count,

    s.first_delivered_purchase_date,
    s.last_delivered_purchase_date,

    DATE(
        s.first_delivered_purchase_date,
        'start of month'
    ) AS cohort_month,

    f.customer_state AS acquisition_state

FROM all_identities a

LEFT JOIN delivered_summary s
    ON a.customer_unique_id = s.customer_unique_id

LEFT JOIN first_order_ranked f
    ON a.customer_unique_id = f.customer_unique_id
   AND f.rn = 1;

CREATE UNIQUE INDEX idx_customer_identity
ON dim_customer_identity(customer_unique_id);


-- One record for each buyer/activity month.
-- Excludes the calendar month containing the latest
-- observed purchase date, because it may be incomplete.

CREATE TABLE fact_customer_month_activity AS
WITH analysis_cutoff AS (
    SELECT
        DATE(
            MAX(purchase_date),
            'start of month',
            '-1 day'
        ) AS cutoff_date
    FROM fact_orders
),

monthly_activity AS (
    SELECT
        c.customer_unique_id,

        DATE(
            o.purchase_date,
            'start of month'
        ) AS activity_month,

        COUNT(DISTINCT o.order_id)
            AS delivered_orders_in_month

    FROM fact_orders o

    JOIN dim_customer c
        ON o.customer_id = c.customer_id

    CROSS JOIN analysis_cutoff cutoff

    WHERE o.is_delivered = 1
      AND DATE(o.purchase_date) <= cutoff.cutoff_date

    GROUP BY
        c.customer_unique_id,
        DATE(o.purchase_date, 'start of month')
)

SELECT
    m.customer_unique_id,
    m.activity_month,
    m.delivered_orders_in_month,

    (
        (
            CAST(STRFTIME('%Y', m.activity_month) AS INTEGER)
            -
            CAST(STRFTIME('%Y', d.cohort_month) AS INTEGER)
        ) * 12
        +
        (
            CAST(STRFTIME('%m', m.activity_month) AS INTEGER)
            -
            CAST(STRFTIME('%m', d.cohort_month) AS INTEGER)
        )
    ) AS months_since_first

FROM monthly_activity m

JOIN dim_customer_identity d
    ON m.customer_unique_id = d.customer_unique_id

WHERE d.cohort_month IS NOT NULL;

CREATE UNIQUE INDEX idx_customer_month_activity
ON fact_customer_month_activity(
    customer_unique_id,
    activity_month
);
