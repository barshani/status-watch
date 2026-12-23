select * 
from {{ ref('fct_incident') }} 
where hours_to_resolve < 0