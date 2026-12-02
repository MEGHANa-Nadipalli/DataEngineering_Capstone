SELECT
    order_id,
    customer_id,
    TRIM(product_name) AS product_name,
    TRIM(category) AS category,
    CAST(amount AS DECIMAL(10,2)) AS amount,
    CAST(order_date AS DATE) AS order_date,
    UPPER(status) AS status
FROM {{ source('raw_retail', 'raw_orders') }}
WHERE order_id IS NOT NULL