CREATE VIEW mart.seller_day AS
WITH item_groups AS (
    SELECT i.seller_id,o.purchased_at::date AS purchase_on,count(*) AS item_rows,
           sum(i.price) FILTER (WHERE i.price>=0) AS gmv_brl,count(DISTINCT i.order_id) AS associated_orders
    FROM core.order_item AS i JOIN core.orders AS o USING (order_id)
    WHERE o.status='delivered'
    GROUP BY i.seller_id,o.purchased_at::date
), outcomes AS (
    SELECT os.seller_id,o.purchase_on,count(o.order_review_score) AS mono_review_count,
           sum(o.order_review_score) AS mono_review_score_sum,
           count(o.late_by_day) AS mono_late_eligible,
           count(*) FILTER (WHERE o.late_by_day) AS mono_late_count
    FROM core.order_seller AS os JOIN mart.order_fact AS o USING (order_id)
    WHERE o.status='delivered' AND o.seller_count=1
    GROUP BY os.seller_id,o.purchase_on
)
SELECT g.*,coalesce(r.mono_review_count,0) AS mono_review_count,r.mono_review_score_sum,
       coalesce(r.mono_late_eligible,0) AS mono_late_eligible,coalesce(r.mono_late_count,0) AS mono_late_count
FROM item_groups AS g LEFT JOIN outcomes AS r USING (seller_id,purchase_on);

CREATE VIEW mart.product_day AS
SELECT i.product_id,o.purchased_at::date AS purchase_on,count(*) AS item_rows,
       count(*) FILTER (WHERE i.price>=0) AS priced_rows,
       sum(i.price) FILTER (WHERE i.price>=0) AS gmv_brl,
       sum(i.freight_value) FILTER (WHERE i.freight_value>=0) AS freight_brl,
       count(DISTINCT i.order_id) AS associated_orders
FROM core.order_item AS i JOIN core.orders AS o USING (order_id) WHERE o.status='delivered'
GROUP BY i.product_id,o.purchased_at::date;

CREATE VIEW mart.buyer_day AS
WITH valid_carts AS (
    SELECT order_id,sum(price+freight_value) AS value FROM core.order_item GROUP BY order_id
    HAVING bool_and(coalesce(price>=0 AND freight_value>=0,false))
)
SELECT c.customer_unique_id AS buyer_id,o.purchased_at::date AS purchase_on,count(*) AS orders,
       count(v.order_id) AS priced_orders,sum(v.value) AS historical_spend_brl
FROM core.orders AS o JOIN core.customer AS c USING (customer_id)
LEFT JOIN valid_carts AS v USING (order_id)
WHERE o.status='delivered' AND c.customer_unique_id IS NOT NULL
GROUP BY c.customer_unique_id,o.purchased_at::date;

CREATE VIEW mart.sales_day AS
SELECT purchase_on,status,count(*) AS orders,count(payment_delta_brl) AS matched_orders,
       sum(item_total_brl) FILTER (WHERE payment_delta_brl IS NOT NULL) AS item_total_paired_brl,
       sum(payment_total_brl) FILTER (WHERE payment_delta_brl IS NOT NULL) AS payment_total_paired_brl
FROM mart.order_fact GROUP BY purchase_on,status;

CREATE VIEW mart.lead AS
SELECT l.*,d.won_at,coalesce(d.deal_timing_state,'no_observed_deal') AS deal_timing_state,
       CASE WHEN d.deal_timing_state='valid' THEN d.won_at::date-l.first_contact_on END AS cycle_days,
       CASE WHEN d.mql_id IS NULL THEN 'no_observed_deal' WHEN d.deal_timing_state='valid' THEN 'linked_valid'
            ELSE 'linked_invalid' END AS outcome_state
FROM core.lead AS l LEFT JOIN core.deal AS d USING (mql_id);

CREATE VIEW mart.deal_followup AS
WITH horizons AS (
    SELECT h.value::smallint AS horizon_days,(p.rules->>'purchase_start')::date AS first,
           (p.rules->>'purchase_end')::date AS last
    FROM ops.parameters AS p CROSS JOIN LATERAL jsonb_array_elements_text(p.rules->'horizons') AS h(value)
), windows AS (
    SELECT d.mql_id,d.won_at,d.seller_id_linked,h.horizon_days,
           (d.won_at+make_interval(days=>h.horizon_days))::timestamp(0) AS window_end_at,
           CASE WHEN d.seller_id_linked IS NULL THEN 'seller_unmatched' ELSE 'linked' END AS link_state,
           coalesce(d.deal_timing_state='valid' AND d.won_at>=h.first
               AND d.won_at+make_interval(days=>h.horizon_days)<=h.last,false) AS eligible_window
    FROM core.deal AS d CROSS JOIN horizons AS h
)
SELECT w.*,CASE WHEN w.eligible_window AND w.link_state='linked' THEN activity.n END AS post_order_count,
       extract(epoch FROM activity.first_order-w.won_at)/86400 AS first_activity_offset_days,
       activity.gmv AS attributable_item_gmv_brl
FROM windows AS w
LEFT JOIN LATERAL (
    SELECT count(*) AS n,min(scope.purchased_at) AS first_order,sum(scope.gmv) AS gmv
    FROM (
        SELECT o.order_id,o.purchased_at,sum(i.price) FILTER (WHERE i.price>=0) AS gmv
        FROM core.order_seller AS s JOIN core.orders AS o USING (order_id)
        JOIN core.order_item AS i USING (order_id,seller_id)
        WHERE s.seller_id=w.seller_id_linked AND o.status='delivered'
          AND o.purchased_at>=w.won_at AND o.purchased_at<w.window_end_at
        GROUP BY o.order_id,o.purchased_at
    ) AS scope
    WHERE w.eligible_window AND w.link_state='linked'
) AS activity ON true;

CREATE VIEW mart.coverage_month AS
WITH events AS (
    SELECT 'purchase'::text AS series,purchased_at::date AS event_on FROM core.orders
    UNION ALL SELECT 'lead_contact',first_contact_on FROM core.lead
    UNION ALL SELECT 'deal_won',won_at::date FROM core.deal WHERE won_at IS NOT NULL
), evidence AS (
    SELECT series,date_trunc('month',event_on)::date AS month_start,count(*) AS records,
           count(DISTINCT event_on)::smallint AS observed_days
    FROM events GROUP BY series,date_trunc('month',event_on)::date
), edges AS (
    SELECT series,min(event_on) AS first,max(event_on) AS last FROM events GROUP BY series
), months AS (
    SELECT DISTINCT month_start,((month_start+interval '1 month')::date-month_start)::smallint AS calendar_days
    FROM core.calendar
)
SELECT s.series,m.month_start,coalesce(e.records,0) AS records,
       coalesce(e.observed_days,0::smallint) AS observed_days,m.calendar_days,
       CASE WHEN e.records IS NULL THEN 'no_observations'
            WHEN b.first>m.month_start AND b.first<(m.month_start+interval '1 month')
              OR b.last>=m.month_start AND b.last<(m.month_start+interval '1 month'-interval '1 day')
            THEN 'edge'
            WHEN e.observed_days<m.calendar_days*.95 THEN 'sparse_observation'
            ELSE 'candidate' END AS coverage_status,
       coalesce(s.series='purchase' AND m.month_start>=(cfg.rules->>'purchase_start')::date
          AND m.month_start+interval '1 month'<=(cfg.rules->>'purchase_end')::date
          AND e.observed_days=m.calendar_days,false) AS comparison_ready
FROM months AS m CROSS JOIN (VALUES('purchase'::text),('lead_contact'),('deal_won')) AS s(series)
CROSS JOIN ops.parameters AS cfg LEFT JOIN edges AS b USING (series)
LEFT JOIN evidence AS e USING (series,month_start);

CREATE VIEW mart.geo_coverage AS
WITH location AS (
    SELECT 'customer_record'::text AS source_side,zip_prefix,state FROM core.customer
    UNION ALL SELECT 'seller',zip_prefix,state FROM core.seller
)
SELECT l.source_side,coalesce(l.state,'unknown')::text AS state_display,count(*) AS population,
       count(g.zip_prefix) AS prefix_matched,
       count(*) FILTER (WHERE g.geo_quality='usable' AND (l.state IS NULL OR l.state=g.state)) AS usable_matched
FROM location AS l LEFT JOIN core.geo_prefix AS g USING (zip_prefix)
GROUP BY l.source_side,coalesce(l.state,'unknown');

CREATE VIEW mart.data_quality AS
SELECT i.run_id,i.source_table,i.rule_id,count(*) AS affected_rows,
       (r.counts->'tables'->i.source_table->>'decoded')::bigint AS source_rows,i.severity
FROM ops.row_issue AS i JOIN ops.load_run AS r USING (run_id)
GROUP BY i.run_id,i.source_table,i.rule_id,i.severity,r.counts;

COMMENT ON VIEW mart.seller_day IS 'Vendedor y fecha de compra, resultados separados de ítems y monovendedor.';
COMMENT ON VIEW mart.product_day IS 'Producto y día de compra con ítems entregados.';
COMMENT ON VIEW mart.buyer_day IS 'Comprador persistente y día de compra de pedidos entregados.';
COMMENT ON VIEW mart.sales_day IS 'Día civil y estado observado, con población monetaria común.';
COMMENT ON VIEW mart.lead IS 'Un lead con acuerdo observado opcional.';
COMMENT ON VIEW mart.deal_followup IS 'Un acuerdo por horizonte, con vínculo y censura independientes.';
COMMENT ON VIEW mart.coverage_month IS 'Serie y mes civil con periodos sin observación.';
COMMENT ON VIEW mart.geo_coverage IS 'Lado geográfico y UF, tres conteos agregados.';
COMMENT ON VIEW mart.data_quality IS 'Intento, tabla y regla, sin payload ni ordinal en salida.';
