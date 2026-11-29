WITH settings AS (SELECT rules FROM ops.parameters),
cutoffs AS (
   SELECT 'historical_technical'::text AS variant,max(purchased_at) AS cutoff FROM core.orders
   UNION ALL SELECT 'operating_all_states',(rules->>'purchase_end')::timestamp FROM settings
   UNION ALL SELECT 'prudent_august',(rules->>'purchase_prudent_end')::timestamp FROM settings
), windows AS (
   SELECT c.variant,c.cutoff,d.mql_id,d.seller_id_linked,d.won_at,h.days,
          d.won_at+make_interval(days=>h.days) AS window_end,
          coalesce(d.won_at+make_interval(days=>h.days)<=c.cutoff AND (c.variant='historical_technical'
              OR d.deal_timing_state='valid' AND d.won_at>=(s.rules->>'purchase_start')::timestamp),false) AS eligible
   FROM core.deal d CROSS JOIN cutoffs c CROSS JOIN (VALUES(30),(60),(90)) h(days) CROSS JOIN settings s
)
SELECT variant,cutoff,days AS horizon_days,count(*) AS agreements,
       count(*) FILTER (WHERE eligible) AS sufficient_window,
       count(*) FILTER (WHERE eligible AND seller_id_linked IS NOT NULL) AS usable_links,
       count(*) FILTER (WHERE eligible AND EXISTS (
          SELECT 1 FROM core.order_seller l JOIN core.orders o USING(order_id)
          WHERE l.seller_id=w.seller_id_linked AND o.purchased_at>=w.won_at AND o.purchased_at<w.window_end
       )) AS activity_any_status,
       count(*) FILTER (WHERE eligible AND EXISTS (
          SELECT 1 FROM core.order_seller l JOIN core.orders o USING(order_id)
          WHERE l.seller_id=w.seller_id_linked AND o.purchased_at>=w.won_at AND o.purchased_at<w.window_end
            AND o.status='delivered'
       )) AS activity_delivered
FROM windows w GROUP BY variant,cutoff,days ORDER BY variant,days;
