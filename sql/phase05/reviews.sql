SELECT m.order_id,m.review_id,m.purchase_on,m.status,m.review_score,m.score_valid,
       m.created_at,m.answered_at,m.title_present,m.message_present,c.customer_unique_id AS buyer_id,
       c.state AS buyer_state
FROM mart.review m JOIN core.orders o USING(order_id) JOIN core.customer c USING(customer_id)
WHERE o.purchased_at>=%(start)s AND o.purchased_at<%(end)s
  AND (%(uf)s::text IS NULL OR c.state=%(uf)s)
  AND (%(status)s::text IS NULL OR m.status=%(status)s)
ORDER BY m.order_id COLLATE "C",m.review_id COLLATE "C"
