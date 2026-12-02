SELECT i.order_id,i.order_item_id,i.price,i.freight_value,p.buyer_id,
       p.buyer_state,s.state AS seller_state,b.zip_prefix AS buyer_prefix,s.zip_prefix AS seller_prefix,
       b.city AS buyer_city,s.city AS seller_city,
       m.distance_state,m.cep_distance_km,m.purchase_on,
       (SELECT count(*) FROM core.order_seller x WHERE x.order_id=o.order_id) AS seller_count,
       CASE WHEN o.delivered_at>=o.purchased_at THEN extract(epoch FROM o.delivered_at-o.purchased_at)::bigint END AS duration_seconds
FROM core.orders o JOIN core.customer b USING(customer_id) JOIN core.order_item i USING(order_id)
JOIN core.seller s USING(seller_id) JOIN mart.item m USING(order_id,order_item_id)
JOIN LATERAL (SELECT b.customer_unique_id AS buyer_id,b.state AS buyer_state) p ON true
WHERE o.status='delivered' AND o.purchased_at>=%(start)s AND o.purchased_at<%(end)s
ORDER BY i.order_id COLLATE "C",i.order_item_id
