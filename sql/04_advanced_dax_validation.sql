

WITH selected_orders AS (

    SELECT DISTINCT
        i.order_id

    FROM fact_order_items AS i

    INNER JOIN dim_product AS p
        ON i.product_id = p.product_id

    WHERE p.category_reporting = 'health_beauty'
)

SELECT
    COUNT(*) AS orders_with_selected_items,

    ROUND(
        100.0 * SUM(o.on_time_delivery)
        /
        NULLIF(
            SUM(o.delivery_kpi_eligible),
            0
        ),
        4
    ) AS on_time_rate_pct,

    ROUND(
        AVG(o.average_review_score),
        4
    ) AS average_review_score,

    ROUND(
        AVG(o.delivery_days),
        4
    ) AS average_delivery_days

FROM fact_orders AS o

INNER JOIN selected_orders AS s
    ON o.order_id = s.order_id;

