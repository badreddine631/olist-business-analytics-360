-- One vote per distinct published tuple with usable worldwide coordinates and recognized UF.
INSERT INTO core.geo_prefix
WITH
cfg AS (
    SELECT (rules->>'geo_radius_km')::double precision AS radius,
           (rules->>'geo_dispersion_km')::double precision AS threshold,
           rules->'geo_rect' AS rect
    FROM ops.parameters
),
source_counts AS (
    SELECT geolocation_zip_code_prefix AS zip_prefix, count(*)::integer AS source_rows,
           count(DISTINCT (geolocation_lat,geolocation_lng)) FILTER (
             WHERE geolocation_lat BETWEEN -90 AND 90 AND geolocation_lng BETWEEN -180 AND 180
           )::integer AS distinct_points,
           count(DISTINCT geolocation_state)::smallint AS distinct_states
    FROM candidate_geolocation
    WHERE geolocation_zip_code_prefix IS NOT NULL
    GROUP BY geolocation_zip_code_prefix
),
tuples AS MATERIALIZED (
    SELECT DISTINCT geolocation_zip_code_prefix AS zip_prefix, geolocation_state AS state,
           city_normalized, geolocation_lat AS lat, geolocation_lng AS lon
    FROM candidate_geolocation
    WHERE geolocation_zip_code_prefix IS NOT NULL AND geolocation_state IS NOT NULL
      AND geolocation_lat BETWEEN -90 AND 90 AND geolocation_lng BETWEEN -180 AND 180
),
state_votes AS (
    SELECT zip_prefix, state, count(*) AS votes, sum(count(*)) OVER (PARTITION BY zip_prefix) AS total
    FROM tuples GROUP BY zip_prefix,state
),
states AS (
    SELECT zip_prefix,state,(votes / total)::numeric(7,6) AS share
    FROM state_votes WHERE 2 * votes > total
),
city_votes AS (
    SELECT t.zip_prefix, t.city_normalized, count(*) AS votes,
           sum(count(*)) OVER (PARTITION BY t.zip_prefix) AS total
    FROM tuples AS t JOIN states AS s USING (zip_prefix,state)
    GROUP BY t.zip_prefix,t.city_normalized
),
cities AS (
    SELECT zip_prefix,city_normalized FROM city_votes
    WHERE city_normalized IS NOT NULL AND 2 * votes > total
),
points AS MATERIALIZED (
    SELECT DISTINCT t.zip_prefix,t.lat,t.lon
    FROM tuples AS t JOIN states AS s USING (zip_prefix,state) LEFT JOIN cities AS c USING (zip_prefix)
    WHERE c.city_normalized IS NULL OR t.city_normalized = c.city_normalized
),
medians AS (
    SELECT zip_prefix, percentile_cont(.5) WITHIN GROUP (ORDER BY lat) AS lat,
           percentile_cont(.5) WITHIN GROUP (ORDER BY lon) AS lon
    FROM points GROUP BY zip_prefix
),
representatives AS (
    SELECT DISTINCT ON (p.zip_prefix) p.zip_prefix,p.lat,p.lon
    FROM points AS p JOIN medians AS m USING (zip_prefix) CROSS JOIN cfg
    ORDER BY p.zip_prefix,core.haversine_km(p.lat,p.lon,m.lat,m.lon,cfg.radius),p.lat,p.lon
),
dispersion AS (
    SELECT r.zip_prefix,r.lat,r.lon,percentile_cont(.9) WITHIN GROUP (
        ORDER BY core.haversine_km(r.lat,r.lon,p.lat,p.lon,cfg.radius)
    ) AS p90
    FROM representatives AS r JOIN points AS p USING (zip_prefix) CROSS JOIN cfg
    GROUP BY r.zip_prefix,r.lat,r.lon
)
SELECT n.zip_prefix,s.state,c.city_normalized,d.lat,d.lon,n.source_rows,n.distinct_points,
       n.distinct_states,s.share,d.p90,
       CASE WHEN n.distinct_points = 0 OR n.distinct_states = 0 THEN 'no_valid_point'
            WHEN s.state IS NULL THEN 'no_majority_uf'
            WHEN d.lat IS NULL THEN 'no_valid_point'
            WHEN d.p90 > cfg.threshold THEN 'dispersed'
            WHEN NOT (d.lat BETWEEN (cfg.rect->>0)::float8 AND (cfg.rect->>1)::float8
                  AND d.lon BETWEEN (cfg.rect->>2)::float8 AND (cfg.rect->>3)::float8) THEN 'heuristic_outside'
            ELSE 'usable' END,
       c.city_normalized IS NULL
FROM source_counts AS n
LEFT JOIN states AS s USING (zip_prefix)
LEFT JOIN cities AS c USING (zip_prefix)
LEFT JOIN dispersion AS d USING (zip_prefix)
CROSS JOIN cfg;
