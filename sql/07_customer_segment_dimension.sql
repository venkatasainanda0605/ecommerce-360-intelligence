
-- Customer Segmentation Dimension
-- One row per customer_unique_id
-- Does not modify existing cohort tables.

DROP TABLE IF EXISTS dim_customer_segment;

CREATE TABLE dim_customer_segment AS

SELECT
    v.customer_unique_id,

    v.delivered_order_count,
    v.delivered_merchandise_cents,
    v.delivered_freight_cents,
    v.delivered_item_count,

    d.first_delivered_purchase_date,
    d.last_delivered_purchase_date,
    d.cohort_month,
    d.acquisition_state,

    CASE
        WHEN v.delivered_order_count = 0
            THEN 'No Delivered Orders'
        WHEN v.delivered_order_count = 1
            THEN '1 Order'
        WHEN v.delivered_order_count = 2
            THEN '2 Orders'
        ELSE '3+ Orders'
    END AS frequency_segment,

    CASE
        WHEN v.delivered_order_count = 0 THEN 0
        WHEN v.delivered_order_count = 1 THEN 1
        WHEN v.delivered_order_count = 2 THEN 2
        ELSE 3
    END AS frequency_sort,

    CASE
        WHEN v.delivered_order_count = 0
            THEN 'No Delivered Orders'
        WHEN v.delivered_merchandise_cents < 10000
            THEN 'Low Value'
        WHEN v.delivered_merchandise_cents < 30000
            THEN 'Medium Value'
        ELSE 'High Value'
    END AS value_segment,

    CASE
        WHEN v.delivered_order_count = 0 THEN 0
        WHEN v.delivered_merchandise_cents < 10000 THEN 1
        WHEN v.delivered_merchandise_cents < 30000 THEN 2
        ELSE 3
    END AS value_sort

FROM customer_value_summary v

INNER JOIN dim_customer_identity d
    ON v.customer_unique_id = d.customer_unique_id;

CREATE UNIQUE INDEX idx_dim_customer_segment
ON dim_customer_segment(customer_unique_id);
