with dates as(
select unnest(generate_series(date '2019-05-07', date '2027-12-31', interval 1 day))::date as date
)
select  
        strftime(date,'%Y%m%d')::int as date_key,
        date,
        year(date) as year,
        month(date) as month,
        dayname(date) as weekday
from dates