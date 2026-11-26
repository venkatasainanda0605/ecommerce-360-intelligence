-- query 1 order and delivery performance


SELECT
    COUNT(*) AS total_orders,
    SUM(is_delivered) AS delivered_orders,
    SUM(is_canceled) AS canceled_orders,

    ROUND(
        100.0 * SUM(is_canceled) / COUNT(*),
        2
    ) AS cancellation_rate_pct,

    ROUND(
        AVG(delivery_days), 2
    ) AS average_delivery_days,

    ROUND(
        100.0 * SUM(on_time_delivery)
        / NULLIF(SUM(delivery_kpi_eligible), 0),
        2
    ) AS on_time_delivery_rate_pct

FROM fact_orders;


-- query 2 delivered merchandise value and freight


SELECT
    COUNT(DISTINCT order_id)
        AS delivered_orders_with_items,

    COUNT(*) AS delivered_items,

    ROUND(
        SUM(price_cents) / 100.0, 2
    ) AS merchandise_value_brl,

    ROUND(
        SUM(freight_cents) / 100.0, 2
    ) AS freight_value_brl,

    ROUND(
        SUM(item_value_with_freight_cents)
        / 100.0, 2
    ) AS merchandise_and_freight_brl

FROM fact_order_items

WHERE is_delivered = 1;


-- query 3 monthly merchandise value


SELECT
    d.year_month,

    COUNT(DISTINCT f.order_id) AS orders,

    COUNT(*) AS items,

    ROUND(
        SUM(f.price_cents) / 100.0, 2
    ) AS merchandise_value_brl

FROM fact_order_items AS f

INNER JOIN dim_date AS d
    ON f.purchase_date = d.calendar_date

WHERE f.is_delivered = 1

GROUP BY
    d.year_month,
    d.year_month_sort

ORDER BY d.year_month_sort;
