WITH history AS (
    SELECT link.seller_id,count(*) AS observed_orders
    FROM core.order_seller link JOIN core.orders o USING(order_id)
    WHERE o.status='delivered' AND o.purchased_at >= %(start)s::date AND o.purchased_at < %(history_cut)s::date
    GROUP BY link.seller_id
),
complete_u AS (
    SELECT i.order_id
    FROM core.order_item i GROUP BY i.order_id
    HAVING bool_and(i.price IS NOT NULL AND i.freight_value IS NOT NULL AND
                    i.price>=0 AND i.freight_value>=0)
)
SELECT f.order_id,f.buyer_id,f.buyer_state,f.purchase_on,f.seller_count,os.seller_id,
       coalesce(h.observed_orders,0) AS seller_history,f.late_by_day,f.late_by_timestamp,
       f.review_rows,f.order_review_score,f.review_alt_first,f.review_alt_mean,
       f.approval_seconds,f.preparation_seconds,f.transit_seconds,f.delivery_seconds,
       CASE WHEN u.order_id IS NOT NULL THEN f.item_total_brl END AS basket
FROM mart.order_fact f
LEFT JOIN core.order_seller os ON os.order_id=f.order_id AND f.seller_count=1
LEFT JOIN history h ON h.seller_id=os.seller_id
LEFT JOIN complete_u u ON u.order_id=f.order_id
WHERE f.status='delivered' AND f.purchase_on >= %(start)s::date AND f.purchase_on < %(end)s::date
ORDER BY f.order_id COLLATE "C"
