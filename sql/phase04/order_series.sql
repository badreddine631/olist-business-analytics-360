SELECT date_trunc('month',o.purchase_on)::date AS month,
       count(*) AS orders, count(DISTINCT o.buyer_id) AS contributors,
       count(*) FILTER (WHERE o.status='delivered') AS delivered,
       count(*) FILTER (WHERE o.status='canceled') AS canceled,
       count(*) FILTER (WHERE o.status='delivered' AND o.buyer_id IS NOT NULL) AS delivered_known_orders,
       count(u.amount) AS complete_orders,sum(u.amount) AS complete_amount
FROM associated_orders o LEFT JOIN complete_carts u USING(order_id)
GROUP BY GROUPING SETS ((date_trunc('month',o.purchase_on)::date),()) ORDER BY month NULLS LAST
