
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    



select email_hash
from "warehouse"."main"."dim_customers"
where email_hash is null



  
  
      
    ) dbt_internal_test