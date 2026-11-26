
-- E-Commerce 360 Intelligence
-- Customer Value Segmentation
-- Stage 1: Customer-level merchandise aggregation

DROP TABLE IF EXISTS customer_value_summary;

CREATE TABLE customer_value_summary AS

WITH delivered_item_value AS (

    SELECT
        c.customer_unique_id,

        SUM(i.price_cents)
            AS delivered_merchandise_cents,

        SUM(i.freight_cents)
            AS delivered_freight_cents,

        COUNT(*)
            AS delivered_item_count

    FROM fact_order_items i

    INNER JOIN fact_orders o
        ON i.order_id = o.order_id

    INNER JOIN dim_customer c
        ON o.customer_id = c.customer_id

    WHERE o.is_delivered = 1

    GROUP BY
        c.customer_unique_id
)

SELECT
    d.customer_unique_id,

    d.delivered_order_count,

    COALESCE(
        v.delivered_merchandise_cents, 0
    ) AS delivered_merchandise_cents,

    COALESCE(
        v.delivered_freight_cents, 0
    ) AS delivered_freight_cents,

    COALESCE(
        v.delivered_item_count, 0
    ) AS delivered_item_count

FROM dim_customer_identity d

LEFT JOIN delivered_item_value v
    ON d.customer_unique_id = v.customer_unique_id;


CREATE UNIQUE INDEX
    idx_customer_value_identity
ON customer_value_summary(
    customer_unique_id
);
