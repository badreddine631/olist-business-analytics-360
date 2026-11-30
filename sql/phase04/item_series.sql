SELECT date_trunc('month',purchase_on)::date AS month,count(*) AS units,
       count(price) FILTER(WHERE price>=0) AS priced_units,
       sum(price) FILTER(WHERE price>=0) AS gmv,
       sum(freight_value) FILTER(WHERE freight_value>=0) AS freight,
       count(freight_value) FILTER(WHERE freight_value>=0) AS freight_units,
       count(DISTINCT buyer_id) AS contributors
FROM selected_items WHERE status='delivered'
GROUP BY GROUPING SETS ((date_trunc('month',purchase_on)::date),()) ORDER BY month NULLS LAST
