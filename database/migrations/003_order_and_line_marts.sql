CREATE VIEW mart.order_fact AS
WITH item_rollup AS (
    SELECT order_id,count(*)::integer AS item_rows,
           CASE WHEN count(price)=count(*) THEN sum(price) END AS item_price_brl,
           CASE WHEN count(freight_value)=count(*) THEN sum(freight_value) END AS freight_brl,
           CASE WHEN count(price+freight_value)=count(*) THEN sum(price+freight_value) END AS item_total_brl
    FROM core.order_item GROUP BY order_id
), payment_rollup AS (
    SELECT order_id,count(*)::integer AS payment_rows,
           CASE WHEN count(payment_value)=count(*) THEN sum(payment_value) END AS payment_total_brl
    FROM core.payment GROUP BY order_id
), review_counts AS (
    SELECT order_id,count(*)::integer AS review_rows FROM core.review GROUP BY order_id
), ranked_reviews AS (
    SELECT order_id,review_score,
           row_number() OVER (PARTITION BY order_id ORDER BY answered_at DESC, created_at DESC, review_id COLLATE "C") AS latest,
           row_number() OVER (PARTITION BY order_id ORDER BY answered_at, created_at, review_id COLLATE "C") AS earliest
    FROM core.review WHERE review_score BETWEEN 1 AND 5 AND answered_at >= created_at
), review_rollup AS (
    SELECT order_id,max(review_score) FILTER (WHERE latest=1) AS order_review_score,
           max(review_score) FILTER (WHERE earliest=1) AS review_alt_first, avg(review_score) AS review_alt_mean
    FROM ranked_reviews GROUP BY order_id
), seller_rollup AS (
    SELECT order_id,count(*)::integer AS seller_count FROM core.order_seller GROUP BY order_id
), enriched AS (
    SELECT o.*, c.customer_unique_id AS buyer_id, c.state AS buyer_state,
           i.item_rows, s.seller_count, i.item_price_brl, i.freight_brl, i.item_total_brl,
           p.payment_rows,p.payment_total_brl,p.payment_total_brl-i.item_total_brl AS payment_delta_brl,
           rc.review_rows,r.order_review_score,r.review_alt_first,r.review_alt_mean,
           (o.status='delivered' AND o.delivered_at>=o.purchased_at
             AND o.promised_at::date>=o.purchased_at::date) AS promise_eligible
    FROM core.orders AS o JOIN core.customer AS c USING (customer_id)
    LEFT JOIN item_rollup AS i USING (order_id)
    LEFT JOIN payment_rollup AS p USING (order_id)
    LEFT JOIN review_counts AS rc USING (order_id)
    LEFT JOIN review_rollup AS r USING (order_id)
    LEFT JOIN seller_rollup AS s USING (order_id)
)
SELECT order_id,status,purchased_at,approved_at,carrier_at,delivered_at,promised_at,
       purchased_at::date AS purchase_on,buyer_id,buyer_state,item_rows,seller_count,
       item_price_brl,freight_brl,item_total_brl,payment_rows,payment_total_brl,payment_delta_brl,
       CASE WHEN item_rows IS NULL AND payment_rows IS NULL THEN 'neither'
            WHEN item_rows IS NULL THEN 'only_payments' WHEN payment_rows IS NULL THEN 'only_items'
            WHEN payment_delta_brl IS NULL THEN 'invalid_amount' WHEN payment_delta_brl=0 THEN 'exact'
            WHEN abs(payment_delta_brl)=(cfg.rules->>'reconciliation_band_brl')::numeric THEN 'one_cent'
            ELSE 'outside_one_cent' END AS reconciliation_state,
       review_rows,order_review_score,review_alt_first,review_alt_mean,
       CASE WHEN status IN ('approved','invoiced','processing','shipped','delivered') AND approved_at>=purchased_at
            THEN extract(epoch FROM approved_at-purchased_at)::bigint END AS approval_seconds,
       CASE WHEN status IN ('shipped','delivered') AND carrier_at>=approved_at
            THEN extract(epoch FROM carrier_at-approved_at)::bigint END AS preparation_seconds,
       CASE WHEN status='delivered' AND delivered_at>=carrier_at
            THEN extract(epoch FROM delivered_at-carrier_at)::bigint END AS transit_seconds,
       CASE WHEN status='delivered' AND delivered_at>=purchased_at
            THEN extract(epoch FROM delivered_at-purchased_at)::bigint END AS delivery_seconds,
       CASE WHEN promise_eligible THEN delivered_at::date>promised_at::date END AS late_by_day,
       CASE WHEN promise_eligible THEN delivered_at>promised_at END AS late_by_timestamp,
       array_remove(ARRAY[
           CASE WHEN purchased_at IS NULL THEN 'purchase_missing' END,
           CASE WHEN approved_at IS NULL THEN 'approval_missing' END,
           CASE WHEN carrier_at IS NULL THEN 'carrier_missing' END,
           CASE WHEN delivered_at IS NULL THEN 'delivery_missing' END,
           CASE WHEN promised_at IS NULL THEN 'promise_missing' END,
           CASE WHEN (status='delivered')<>(delivered_at IS NOT NULL) THEN 'delivery_status_conflict' END,
           CASE WHEN promised_at::time <> time '00:00' THEN 'promise_non_midnight' END
       ],NULL) || pairs.flags AS order_quality_flags
FROM enriched CROSS JOIN ops.parameters AS cfg
CROSS JOIN LATERAL (
  SELECT coalesce(array_agg(v.label || '_' || resolution.code ORDER BY v.ordinal,resolution.ord)
      FILTER (WHERE CASE resolution.code WHEN 'timestamp' THEN v.actual<v.previous
                                         ELSE v.actual::date<v.previous::date END),ARRAY[]::text[]) AS flags
  FROM (VALUES (1,'approval_before_purchase',approved_at,purchased_at),
               (2,'carrier_before_purchase',carrier_at,purchased_at),
               (3,'delivery_before_purchase',delivered_at,purchased_at),
               (4,'carrier_before_approval',carrier_at,approved_at),
               (5,'delivery_before_approval',delivered_at,approved_at),
               (6,'delivery_before_carrier',delivered_at,carrier_at),
               (7,'estimate_before_purchase',promised_at,purchased_at)) AS v(ordinal,label,actual,previous)
  CROSS JOIN (VALUES (1,'timestamp'),(2,'calendar_day')) AS resolution(ord,code)
) AS pairs;

CREATE VIEW mart.item AS
SELECT i.order_id,i.order_item_id,i.seller_id,i.product_id,i.price,i.freight_value,i.shipping_limit_at,
       o.status,o.purchased_at::date AS purchase_on,p.category_code,s.state AS seller_state,
       c.state AS buyer_state,p.product_weight_g,p.product_length_cm,p.product_width_cm,p.product_height_cm,
       CASE WHEN quality.state IN ('usable','uf_unchecked') THEN core.haversine_km(
           gs.latitude,gs.longitude,gc.latitude,gc.longitude,(cfg.rules->>'geo_radius_km')::float8
       ) END AS cep_distance_km,
       quality.state AS distance_state
FROM core.order_item AS i JOIN core.orders AS o USING (order_id)
JOIN core.customer AS c USING (customer_id)
JOIN core.product AS p USING (product_id) JOIN core.seller AS s USING (seller_id)
LEFT JOIN core.geo_prefix AS gc ON c.zip_prefix=gc.zip_prefix
LEFT JOIN core.geo_prefix AS gs ON s.zip_prefix=gs.zip_prefix
CROSS JOIN ops.parameters AS cfg
CROSS JOIN LATERAL (SELECT CASE
   WHEN gc.zip_prefix IS NULL OR gs.zip_prefix IS NULL THEN 'prefix_unmatched'
   WHEN gc.geo_quality<>'usable' OR gs.geo_quality<>'usable' THEN 'reference_unusable'
   WHEN c.state<>gc.state OR s.state<>gs.state THEN 'uf_discordant'
   WHEN c.state IS NULL OR s.state IS NULL THEN 'uf_unchecked'
   ELSE 'usable' END AS state) AS quality;

CREATE VIEW mart.payment AS
SELECT p.*,o.status,o.purchased_at::date AS purchase_on
FROM core.payment AS p JOIN core.orders AS o USING (order_id);

CREATE VIEW mart.review AS
SELECT r.*,o.status,o.purchased_at::date AS purchase_on,
       coalesce(r.review_score BETWEEN 1 AND 5,false) AS score_valid
FROM core.review AS r JOIN core.orders AS o USING (order_id);

COMMENT ON VIEW mart.order_fact IS 'Un pedido, con agregados de cada hecho calculados por separado.';
COMMENT ON VIEW mart.item IS 'Un ítem, con enriquecimiento dimensional y distancia aproximada.';
COMMENT ON VIEW mart.payment IS 'Un pago, atribuido a la fecha de compra del pedido.';
COMMENT ON VIEW mart.review IS 'Una reseña a grano de par reseña-pedido, con marcas de presencia.';
