-- One row per aggregate, no source IDs, comments or point coordinates.
WITH seq AS (
  SELECT status, pairs.pair, pairs.actual, pairs.previous
  FROM core.orders AS o
  CROSS JOIN LATERAL (VALUES
    ('approval_purchase',approved_at,purchased_at),('carrier_purchase',carrier_at,purchased_at),
    ('delivery_purchase',delivered_at,purchased_at),('carrier_approval',carrier_at,approved_at),
    ('delivery_approval',delivered_at,approved_at),('delivery_carrier',delivered_at,carrier_at),
    ('estimate_purchase',promised_at,purchased_at)
  ) AS pairs(pair,actual,previous)
), seq_agg AS (
  SELECT coalesce(status,'ALL') AS status,pair,
         count(*) FILTER (WHERE actual IS NOT NULL AND previous IS NOT NULL) AS eligible,
         count(*) FILTER (WHERE actual<previous) AS reversed_timestamp,
         count(*) FILTER (WHERE actual::date<previous::date) AS reversed_day
  FROM seq GROUP BY GROUPING SETS ((pair),(status,pair))
)
SELECT
 (SELECT jsonb_agg(to_jsonb(seq_agg) ORDER BY status,pair) FROM seq_agg) AS sequence,
 (SELECT jsonb_agg(to_jsonb(x) ORDER BY status) FROM
    (SELECT status,count(*) AS orders,count(*) FILTER(WHERE approved_at IS NULL) AS missing_approval,
           count(*) FILTER(WHERE carrier_at IS NULL) AS missing_carrier,
           count(*) FILTER(WHERE delivered_at IS NULL) AS missing_delivery,
           count(*) FILTER(WHERE promised_at IS NULL) AS missing_promise
     FROM core.orders GROUP BY status) AS x) AS missing_events,
 (SELECT jsonb_build_object('original_scope',count(*) FILTER (WHERE delivered_at IS NOT NULL AND promised_at IS NOT NULL),
    'same_day_after_promise',count(*) FILTER (WHERE delivered_at::date=promised_at::date AND delivered_at>promised_at),
    'candidate_scope',count(late_by_day),'candidate_same_day',count(*) FILTER(WHERE NOT late_by_day AND late_by_timestamp))
  FROM mart.order_fact) AS promise,
 (SELECT jsonb_build_object('reviews',count(*),'with_text',count(*) FILTER(WHERE message_present),
    'repeated_orders',(SELECT count(*) FROM (SELECT order_id FROM core.review GROUP BY order_id HAVING count(*)>1) q),
    'repeated_ids',(SELECT count(*) FROM (SELECT review_id FROM core.review GROUP BY review_id HAVING count(*)>1) q),
    'multi_seller_reviews',(SELECT count(*) FROM mart.order_fact WHERE seller_count>1 AND order_review_score IS NOT NULL),
    'latest_vs_first_different',(SELECT count(*) FROM mart.order_fact WHERE order_review_score<>review_alt_first))
  FROM core.review) AS reviews,
 (SELECT jsonb_build_object('category_missing',count(*) FILTER (WHERE p.category_code IS NULL),
    'translation_missing',count(*) FILTER (WHERE p.category_code IS NOT NULL AND c.category_label_en IS NULL),
    'weight_zero',count(*) FILTER(WHERE p.product_weight_g=0))
  FROM core.product p LEFT JOIN core.category c USING(category_code)) AS products,
 (SELECT jsonb_build_object('payment_zero',count(*) FILTER(WHERE payment_value=0),
    'card_installments_zero',count(*) FILTER(WHERE payment_type='credit_card' AND payment_installments=0),
    'freight_zero',(SELECT count(*) FROM core.order_item WHERE freight_value=0)) FROM core.payment) AS zeros,
 (SELECT jsonb_build_object('lead_rows',(SELECT count(*) FROM core.lead),
    'deal_rows',count(*),'unmatched_seller',count(*) FILTER(WHERE seller_id_linked IS NULL),
    'before_contact',count(*) FILTER(WHERE deal_timing_state='before_contact'),
    'zero_observed',count(*) FILTER(WHERE declared_revenue_state='zero_observed'),
    'after_last_purchase',count(*) FILTER(WHERE won_at>(SELECT max(purchased_at) FROM core.orders)),
    'lead_without_observed_deal',(SELECT count(*) FROM mart.lead WHERE outcome_state='no_observed_deal')) FROM core.deal) AS funnel,
 (SELECT jsonb_build_object('staging_rows',count(*),
    'outside_rectangle',count(*) FILTER(WHERE geolocation_lat NOT BETWEEN -34 AND 6 OR geolocation_lng NOT BETWEEN -74 AND -25),
    'exact_extra',count(*)-count(DISTINCT(geolocation_zip_code_prefix,geolocation_lat,geolocation_lng,geolocation_city,geolocation_state)),
    'multiple_coordinate_prefixes',(SELECT count(*) FROM core.geo_prefix WHERE distinct_points>1),
    'join_customer',(SELECT count(*) FROM core.customer c LEFT JOIN core.geo_prefix g USING(zip_prefix)),
    'join_seller',(SELECT count(*) FROM core.seller c LEFT JOIN core.geo_prefix g USING(zip_prefix)),
    'unmatched_customer',(SELECT sum(population-prefix_matched) FROM mart.geo_coverage WHERE source_side='customer_record'),
    'unmatched_seller',(SELECT sum(population-prefix_matched) FROM mart.geo_coverage WHERE source_side='seller'))
  FROM stg.geolocation) AS geography;
