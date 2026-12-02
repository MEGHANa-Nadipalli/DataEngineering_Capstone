
    

    create  table
      "warehouse"."main"."dim_customers__dbt_tmp"
  
    
    as (
      SELECT
    customer_id,
    masked_name,
    email_hash,
    city,
    tier,
    dbt_valid_from AS valid_from,
    dbt_valid_to AS valid_to,
    CASE WHEN dbt_valid_to IS NULL THEN TRUE ELSE FALSE END AS is_current
FROM "warehouse"."main"."snap_customers"
    );
    
  