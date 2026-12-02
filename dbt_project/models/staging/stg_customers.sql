SELECT
    customer_id,
    masked_name,
    email_hash,
    phone_hash,
    city,
    tier,
    CAST(updated_at AS TIMESTAMP) AS updated_at
FROM {{ source('raw_retail', 'raw_customers') }}