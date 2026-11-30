SELECT date_trunc('month',purchase_on)::date AS month,status,
       count(*) AS orders,count(DISTINCT buyer_id) AS contributors
FROM associated_orders GROUP BY 1,2 ORDER BY 1,2
