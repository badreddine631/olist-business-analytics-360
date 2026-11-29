CREATE VIEW consume.release_status WITH (security_barrier=true) AS
SELECT r.release_key,r.rule_version,r.finished_at
FROM ops.active_release AS a JOIN ops.load_run AS r USING (run_id);

-- No overlapping subtotal, geography, keys, comments, monetary detail or small cell counts.
CREATE VIEW consume.purchase_month_coverage WITH (security_barrier=true) AS
SELECT m.month_start,
       CASE WHEN m.records >= (p.rules->>'consumer_min_orders')::integer THEN m.records END AS observed_orders,
       CASE WHEN m.records >= (p.rules->>'consumer_min_orders')::integer THEN m.observed_days END AS observed_days,
       m.calendar_days,
       CASE WHEN m.records < (p.rules->>'consumer_min_orders')::integer THEN 'suppressed'
            ELSE m.coverage_status END AS coverage_status,m.comparison_ready
FROM mart.coverage_month AS m CROSS JOIN ops.parameters AS p WHERE m.series='purchase';

REVOKE ALL ON SCHEMA ops,stg,core,mart,consume FROM PUBLIC;
REVOKE ALL ON ALL TABLES IN SCHEMA ops,stg,core,mart,consume FROM PUBLIC;
REVOKE ALL ON ALL SEQUENCES IN SCHEMA ops,stg,core,mart,consume FROM PUBLIC;
REVOKE ALL ON ALL FUNCTIONS IN SCHEMA ops,stg,core,mart,consume FROM PUBLIC;

GRANT USAGE ON SCHEMA ops,stg,core,mart TO olist_loader;
GRANT SELECT,INSERT,UPDATE,DELETE ON ALL TABLES IN SCHEMA stg,core TO olist_loader;
GRANT SELECT,INSERT,UPDATE ON ops.load_run TO olist_loader;
GRANT SELECT,INSERT,UPDATE ON ops.active_release,ops.parameters TO olist_loader;
GRANT SELECT,INSERT ON ops.row_issue TO olist_loader;
GRANT USAGE,SELECT ON SEQUENCE ops.load_run_run_id_seq TO olist_loader;
GRANT SELECT ON ALL TABLES IN SCHEMA mart TO olist_loader;
GRANT EXECUTE ON FUNCTION core.haversine_km(double precision,double precision,double precision,double precision,double precision)
  TO olist_loader,olist_analyst;
GRANT USAGE ON SCHEMA core,mart TO olist_analyst;
GRANT SELECT ON ALL TABLES IN SCHEMA core,mart TO olist_analyst;
GRANT USAGE ON SCHEMA consume TO olist_consumer;
GRANT SELECT ON consume.release_status,consume.purchase_month_coverage TO olist_consumer;
