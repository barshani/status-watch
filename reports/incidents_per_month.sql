select d.year, d.month , count(i.name) as num_incidents
from fct_incident i
left join dim_date d on d.date_key=i.created_date_key
group by d.month, d.year
order by d.year, d.month asc