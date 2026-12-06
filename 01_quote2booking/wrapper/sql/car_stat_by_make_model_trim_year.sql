SELECT 
d.car_manufacturer car_make,
d.car_model car_model,
d.year_manufactured car_year ,
d.car_trim car_trim,
COUNT(*) as car_count,
MIN(d.car_selling_price_car) min_selling_price,
AVG(d.car_selling_price_car) avg_selling_price,
MAX(d.car_selling_price_car) max_selling_price,
MIN(d.car_selling_price_car_usd) min_selling_price_usd,
AVG(d.car_selling_price_car_usd) avg_selling_price_usd,
MAX(d.car_selling_price_car_usd) max_selling_price_usd,
MIN(d.car_purchase_price_car) min_purchase_price,
AVG(d.car_purchase_price_car) avg_purchase_price,
MAX(d.car_purchase_price_car) max_purchase_price,
MIN(d.car_purchase_price_car_usd) min_purchase_price_usd,
AVG(d.car_purchase_price_car_usd) avg_purchase_price_usd,
MAX(d.car_purchase_price_car_usd) max_purchase_price_usd,
MIN(d.margin) as min_margin,
AVG(d.margin) as avg_margin,
MAX(d.margin) as max_margin
FROM `abc-bi-prod.country_mart_MX.Cars` d
WHERE 
d.deleted_at is null
AND d.car_created > '{{params.start_date_of_statistics_interval}}'
AND d.car_selling_price_car > 0
AND d.car_purchase_price_car > 0
AND d.car_manufacturer = '{{params.make}}'
AND d.car_model = '{{params.model}}'
AND d.year_manufactured = {{params.year}}
AND d.car_trim = '{{params.trim}}'
GROUP BY 1,2,3,4