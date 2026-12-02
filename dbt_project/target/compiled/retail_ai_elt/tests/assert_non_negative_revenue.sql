SELECT order_id, net_revenue
FROM "warehouse"."main"."fact_orders"
WHERE net_revenue < 0