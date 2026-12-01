SELECT f.order_id,f.buyer_id,f.buyer_state,f.status,f.purchase_on,
       f.purchased_at,f.approved_at,f.carrier_at,f.delivered_at,f.promised_at,
       f.approval_seconds,f.preparation_seconds,f.transit_seconds,f.delivery_seconds,
       f.late_by_day,f.late_by_timestamp,f.order_quality_flags,f.seller_count,
       coalesce(f.review_rows,0) AS review_rows,
       f.order_review_score,f.review_alt_first,f.review_alt_mean
FROM mart.order_fact f
WHERE f.purchased_at>=%(start)s AND f.purchased_at<%(end)s
  AND (%(uf)s::text IS NULL OR f.buyer_state=%(uf)s)
  AND (%(status)s::text IS NULL OR f.status=%(status)s)
  AND (NOT %(item_filter)s::boolean OR EXISTS (
      SELECT 1 FROM core.order_item i JOIN core.product p USING(product_id)
      WHERE i.order_id=f.order_id
        AND (%(seller)s::text IS NULL OR i.seller_id=%(seller)s)
        AND (%(category)s::text IS NULL OR p.category_code=%(category)s)
        AND (%(product)s::text IS NULL OR i.product_id=%(product)s)
  ))
ORDER BY f.order_id COLLATE "C"
