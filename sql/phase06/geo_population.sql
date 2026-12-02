WITH entity AS (
  SELECT 'customer_record' AS side,state,zip_prefix FROM core.customer
  UNION ALL SELECT 'seller',state,zip_prefix FROM core.seller
)
SELECT e.side,coalesce(e.state,'unknown') AS uf,count(*) AS records,
       count(g.zip_prefix) AS matched,
       count(*) FILTER (WHERE g.geo_quality='usable' AND (e.state=g.state OR e.state IS NULL)) AS usable,
       count(*) FILTER (WHERE g.zip_prefix IS NULL) AS unmatched,
       count(*) FILTER (WHERE g.zip_prefix IS NOT NULL AND g.geo_quality<>'usable') AS bad_reference,
       count(*) FILTER (WHERE g.geo_quality='usable' AND e.state IS NOT NULL AND e.state<>g.state) AS uf_discordant,
       count(*) FILTER (WHERE e.state IS NULL) AS uf_unknown,
       count(*) FILTER (WHERE g.geo_quality='usable' AND e.state=g.state) AS confirmed_uf
FROM entity e LEFT JOIN core.geo_prefix g USING(zip_prefix)
GROUP BY 1,2 ORDER BY 1,2
