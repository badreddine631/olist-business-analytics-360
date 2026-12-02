WITH cutoffs AS (
  SELECT 'principal' AS variant,%(end)s::timestamp AS cutoff,false AS all_states
  UNION ALL SELECT 'prudent',%(prudent)s::timestamp,false
  UNION ALL SELECT 'technical',max(purchased_at),false FROM core.orders
  UNION ALL SELECT 'all_states',%(end)s::timestamp,true
), windows AS (
  SELECT d.mql_id,d.seller_id_linked,d.won_at,d.deal_timing_state,l.origin,d.business_type,
         c.variant,c.cutoff,c.all_states,h.days,
         d.won_at+make_interval(days=>h.days) AS closes,
         d.won_at+make_interval(days=>%(max_horizon)s) AS common_closes,
         CASE WHEN d.deal_timing_state<>'valid' THEN 'invalid'
              WHEN d.won_at<%(start)s::timestamp THEN 'before_co01'
              WHEN d.won_at+make_interval(days=>h.days)>c.cutoff THEN 'censored'
              ELSE 'mature' END AS window_state
  FROM core.deal d JOIN core.lead l USING(mql_id) CROSS JOIN cutoffs c
  CROSS JOIN unnest(%(horizons)s::int[]) AS h(days)
), seller_activity AS MATERIALIZED (
  SELECT i.seller_id,o.order_id,o.purchased_at,o.status,count(*)::integer AS lines,
         sum(i.price) FILTER (WHERE i.price>=0) AS gmv
  FROM core.order_item i JOIN core.orders o USING(order_id)
  WHERE o.purchased_at>=%(start)s::timestamp
    AND EXISTS (SELECT 1 FROM core.deal d WHERE d.seller_id_linked=i.seller_id)
  GROUP BY 1,2,3,4
), matches AS (
  SELECT w.variant,w.days,w.mql_id,count(*) AS post_orders,sum(x.lines)::bigint AS post_lines,
         sum(x.gmv) AS gmv,min(x.purchased_at) AS first_at,
         array_agg(x.order_id ORDER BY x.order_id COLLATE "C") AS pairs
  FROM windows w JOIN seller_activity x ON x.seller_id=w.seller_id_linked
   AND (w.all_states OR x.status='delivered')
   AND x.purchased_at>=w.won_at AND x.purchased_at<w.closes
  WHERE w.window_state='mature'
  GROUP BY 1,2,3
)
SELECT w.*,
       CASE WHEN w.window_state='mature' AND w.seller_id_linked IS NOT NULL THEN coalesce(m.post_orders,0) END AS post_orders,
       CASE WHEN w.window_state='mature' AND w.seller_id_linked IS NOT NULL THEN coalesce(m.post_lines,0) END AS post_lines,
       CASE WHEN m.post_orders IS NOT NULL THEN m.gmv
            WHEN w.window_state='mature' AND w.seller_id_linked IS NOT NULL THEN 0::numeric END AS gmv,
       m.first_at,extract(epoch FROM m.first_at-w.won_at)/86400 AS offset_days,m.pairs
FROM windows w LEFT JOIN matches m USING(variant,days,mql_id)
ORDER BY w.variant,w.days,w.mql_id COLLATE "C"
