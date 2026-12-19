with vendors_unique as (select distinct vendor from {{ref('stg_incidents')}})
select row_number() over (order by vendor) as vendor_key,
       vendor as vendor_name
from vendors_unique