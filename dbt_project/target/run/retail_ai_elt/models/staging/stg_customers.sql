
  
  create view "warehouse"."main"."stg_customers__dbt_tmp" as (
    SELECT
    customer_id,
    masked_name,
    email_hash,
    phone_hash,
    city,
    tier,
    CAST(updated_at AS TIMESTAMP) AS updated_at
FROM "warehouse"."main"."raw_customers"
  );
