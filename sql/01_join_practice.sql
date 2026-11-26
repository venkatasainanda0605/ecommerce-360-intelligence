-- queey 1 combine orders with customers


SELECT
    o.order_id,
    o.order_status,
    o.purchase_date,
    c.customer_unique_id,
    c.customer_city,
    c.customer_state

FROM stg_orders AS o

INNER JOIN stg_customers AS c
    ON o.customer_id = c.customer_id

LIMIT 10;



-- query 2 aggregate payments by order


SELECT
    order_id,
    COUNT(*) AS payment_entries,
    SUM(payment_value_cents) / 100.0
        AS total_payment_brl

FROM stg_payments

GROUP BY order_id

HAVING COUNT(*) > 1

ORDER BY payment_entries DESC

LIMIT 10;



-- query 3 aggregate reviews by order


SELECT
    order_id,
    COUNT(*) AS review_count,
    ROUND(AVG(review_score), 2)
        AS average_review_score

FROM stg_reviews

WHERE valid_review_score = 1

GROUP BY order_id

HAVING COUNT(*) > 1

ORDER BY review_count DESC

LIMIT 10;
