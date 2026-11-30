, prior_buyers AS MATERIALIZED (
 SELECT DISTINCT c.customer_unique_id AS buyer_id
 FROM core.orders o JOIN core.customer c USING(customer_id)
 WHERE o.status='delivered' AND o.purchased_at<%(start)s::date AND c.customer_unique_id IS NOT NULL
)
SELECT o.buyer_id,min(o.purchase_on) AS first_in_window,max(o.purchase_on) AS last_in_window,
       count(*) AS orders,count(c.amount) AS complete_orders,sum(c.amount) AS spend,
       (p.buyer_id IS NOT NULL) AS has_prior
FROM selected_orders o LEFT JOIN complete_carts c USING(order_id)
LEFT JOIN prior_buyers p ON p.buyer_id=o.buyer_id
WHERE o.status='delivered' AND o.buyer_id IS NOT NULL
GROUP BY o.buyer_id,p.buyer_id ORDER BY o.buyer_id COLLATE "C"
