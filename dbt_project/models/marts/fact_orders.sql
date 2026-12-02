SELECT
    o.order_id,
    o.customer_id,
    c.city AS customer_city,
    c.tier AS customer_tier,
    o.product_name,
    o.category,
    o.amount,
    CASE WHEN o.status = 'COMPLETED' THEN o.amount ELSE 0 END AS net_revenue,
    o.order_date,
    o.status
FROM {{ ref('stg_orders') }} o
LEFT JOIN {{ ref('dim_customers') }} c
    ON o.customer_id = c.customer_id
    AND c.is_current = TRUE