use FoodMarket;
go

--Customer order summary view regarding revenue, orders and average value per sutomer id
create or alter view gold.vw_customer_order_summary as
select customer_id, count(order_id) as number_of_orders,
	   sum(order_amount_eur) as total_revenue,
	   avg(order_amount_eur) as average_order_value
from gold.FactOrder
group by customer_id
having 
	   count(order_id) >= 10 and avg(order_amount_eur) > 20

select *
from gold.vw_customer_order_summary

--Customer metrics, splitting customers into 3 groups, each group is conclued based on number of orders adn how much the customer has spent
create or alter view gold.vw_customer_segment as
with customer_metrics as (
	select customer_id,
		   count(distinct order_id) as number_of_orders,
		   sum(order_amount_eur) as total_spend
	from   gold.FactOrder
	group by customer_id
)
select customer_id,
	   number_of_orders, 
	   total_spend,
	   case	
		when total_spend >= 3000 and number_of_orders >= 30 then 'VIP'
		when total_spend >= 1500 and number_of_orders >=15 then 'High Value'
		when total_spend >= 500 and number_of_orders >=5 then 'Medium Value'
		else 'Low Value'
	   end as customer_segment
from customer_metrics;

select *
from gold.vw_customer_segment

--Restaurant rankings within each city
create or alter view gold.vw_restaurant_performance_rank as

with restaurant_metrics as (
	select	r.restaurant_id,
			r.restaurant_name,
			r.city_id,
			sum(f.order_amount_eur) as total_revenue,
			avg(f.customer_rating) as avg_customer_rating
	from	gold.FactOrder f inner join gold.DimRestaurant r on f.restaurant_id = r.restaurant_id
	group by	r.restaurant_id,
				r.restaurant_name,
				r.city_id
)
select	restaurant_id,
		restaurant_name,
		city_id,
		total_revenue,
		avg_customer_rating,
		rank() over(
			partition by city_id
			order by total_revenue desc
		)as restaurant_rank
from	restaurant_metrics

select *
from gold.vw_restaurant_performance_rank

--select count(distinct restaurant_name) imamo 400 distinct id restorana ali 60 distinct imena sto moze da bude legitimno jer sta ako je u pitanju lanac restorana u jednom gradu
--from gold.vw_restaurant_performance_rank

--Delivery trends, month over month growth in % and a 3-month moving average
create or alter view gold.vw_delivery_trends as

with monthly_metrics as (
    select
        datefromparts(year(order_datetime), month(order_datetime), 1) as month_date,
        count(distinct order_id) as number_of_orders,
        sum(order_amount_eur) as revenue
    from gold.FactOrder
    group by
        year(order_datetime),
        month(order_datetime)
),
monthly_growth as (
    select
        month_date,
        number_of_orders,
        revenue,
        lag(revenue) over (
            order by month_date
        ) as previous_month_revenue
    from monthly_metrics
),
monthly_trends as (
    select
        month_date,
        number_of_orders,
        revenue,
        case
            when previous_month_revenue is null
                 or previous_month_revenue = 0 then null
            else
                (revenue - previous_month_revenue) * 100.0
                / previous_month_revenue
        end as month_over_month_growth,

        avg(revenue) over (
            order by month_date
            rows between 2 preceding and current row
        ) as moving_average_3_months

    from monthly_growth
)
select *
from monthly_trends

select *
from gold.vw_delivery_trends;

--Joining City Market Metrics with Orders in order to analyze inflation and delivery cost
create or alter view gold.vw_market_effect as
with monthly_order_metrics as (
	select	city_id,
			datefromparts(year(order_datetime), month(order_datetime), 1) as month_date,
			count(order_id) as number_of_orders,
			sum(order_amount_eur) total_revenue,
			avg(delivery_fee_eur) as average_fee
	from	gold.FactOrder
	group by city_id, year(order_datetime), month(order_datetime)
)
select	m.city_id,
		m.month_date,
		m.inflation_rate_percent,
		m.delivery_cost_per_km_eur,
		coalesce(o.number_of_orders, 0) as num_of_orders,
		coalesce(o.total_revenue, 0) as revenue,
		o.average_fee
from	gold.FactCityMarketMetrics m left join monthly_order_metrics o 
		on m.city_id = o.city_id and m.month_date = o.month_date

select *
from gold.vw_market_effect

--my personal views

--How does a certain age group affect revenue
create or alter view gold.vw_revenue_by_age_group as
select	p.age_group,
		count(distinct p.person_id) as number_of_customers,
		count(f.order_id) as number_of_orders,
		sum(f.order_amount_eur) as revenue,
		sum(f.order_amount_eur) / count(distinct p.person_id) average_spending
from	gold.FactOrder f inner join gold.DimPeople p on f.customer_id = p.person_id and p.person_type = 'Customer'
group by p.age_group;

select *
from gold.vw_revenue_by_age_group
order by average_spending desc;

--How does city population affect unemployment

create or alter view gold.vw_population_unemployment as

select
    c.city_id,
    c.city_name,
    c.country,
    c.population,
    c.size_category,
    f.month_date,
    f.unemployment_rate_percent,
    f.avg_order_value_eur,
    f.active_customers_count

from gold.FactCityMarketMetrics f

inner join gold.DimCities c
    on f.city_id = c.city_id;

select *
from gold.vw_population_unemployment;

--Which gender rates the highest
create or alter view gold.vw_rating_by_gender as

select
    p.gender,
    count(f.customer_rating) as number_of_ratings,
    avg(f.customer_rating) as average_customer_rating,
    count(distinct f.customer_id) as number_of_customers
from gold.FactOrder f
inner join gold.DimPeople p
    on f.customer_id = p.person_id
where
    p.person_type = 'Customer'
    and f.customer_rating is not null
group by
    p.gender;

select *
from gold.vw_rating_by_gender
order by average_customer_rating desc;

--Do deliveries take longer to deliver on weekend and how to weekends affect revenue

create or alter view gold.vw_weekend_vs_weekday as

select
    d.is_weekend,
    count(f.order_id) as number_of_orders,
    avg(cast(f.delivery_time_minutes as float)) as average_delivery_time,
    sum(f.order_amount_eur) as total_revenue,
    avg(f.order_amount_eur) as average_order_value
from gold.FactOrder f
inner join gold.DimDate d
    on f.order_datetime = d.date_id
group by
    d.is_weekend;

select *
from gold.vw_weekend_vs_weekday

--Do restaurants who offer more dishes earn more money
create or alter view gold.vw_dishes_vs_revenue as

select
    r.restaurant_id,
    r.restaurant_name,
    r.number_of_dishes,
    count(f.order_id) as number_of_orders,
    sum(f.order_amount_eur) as total_revenue,
    avg(f.order_amount_eur) as average_order_value
from gold.DimRestaurant r
inner join gold.FactOrder f
    on r.restaurant_id = f.restaurant_id
group by
    r.restaurant_id,
    r.restaurant_name,
    r.number_of_dishes;

select *
from gold.vw_dishes_vs_revenue
order by total_revenue desc;

create or alter view gold.vw_people_by_city_gender as
select
    c.city_name,
    p.gender,
    count(distinct p.person_id) as number_of_people
from gold.DimPeople p
inner join gold.DimCities c
    on p.city_id = c.city_id
where p.person_type = 'Customer'
group by
    c.city_name,
    p.gender;

select *
from gold.vw_people_by_city_gender

create or alter view gold.vw_dish_popularity as
select	dish_name,
		price_eur,
		popularity_score
from	gold.DimDish;

create or alter view gold.vw_cuisine_popularity as
select cc.cuisine_name, count(distinct f.order_id) as number_of_orders 
from gold.FactOrder f inner join gold.DimRestaurant r on f.restaurant_id = r.restaurant_id
	inner join gold.DimCuisineCategory cc on r.cuisine_category_id = cc.cuisine_category_id
group by cc.cuisine_name;

select *
from gold.vw_cuisine_popularity
