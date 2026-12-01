SELECT m.order_id,m.order_item_id,m.seller_id,m.category_code,m.price,m.freight_value,
       m.purchase_on,m.buyer_state,m.seller_state,c.customer_unique_id AS buyer_id,
       m.status,m.distance_state,m.cep_distance_km
FROM mart.item m JOIN core.orders o USING(order_id) JOIN core.customer c USING(customer_id)
WHERE o.purchased_at>=%(start)s AND o.purchased_at<%(end)s AND m.status='delivered'
  AND (%(status)s::text IS NULL OR m.status=%(status)s)
  AND (%(uf)s::text IS NULL OR m.buyer_state=%(uf)s)
  AND (%(seller)s::text IS NULL OR m.seller_id=%(seller)s)
  AND (%(category)s::text IS NULL OR m.category_code=%(category)s)
  AND (%(product)s::text IS NULL OR m.product_id=%(product)s)
ORDER BY m.order_id COLLATE "C",m.order_item_id
