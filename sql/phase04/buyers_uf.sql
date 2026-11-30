, member AS (
 SELECT o.buyer_state,o.buyer_id,count(*) AS orders,count(c.amount) AS complete_orders,sum(c.amount) AS spend
 FROM selected_orders o LEFT JOIN complete_carts c USING(order_id)
 WHERE o.status='delivered' AND o.buyer_id IS NOT NULL
 GROUP BY 1,2
)
SELECT buyer_state,count(*) AS buyers,count(*) FILTER(WHERE orders>=2) AS repeat_buyers,
       sum(orders)::bigint AS orders,sum(complete_orders)::bigint AS complete_orders,
       sum(spend) AS spend,count(spend) AS buyers_with_spend
FROM member GROUP BY 1 ORDER BY buyer_state COLLATE "C"
