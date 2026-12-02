SELECT order_id, net_revenue
FROM {{ ref('fact_orders') }}
WHERE net_revenue < 0