-- Deterministically choose 25 small reference groups. Temporary dictionary restores exact city rule.
WITH sample AS (
  SELECT g.zip_prefix,g.state,g.city_normalized,g.latitude,g.longitude
  FROM core.geo_prefix g WHERE g.state IS NOT NULL AND g.latitude IS NOT NULL
       AND g.distinct_points BETWEEN 2 AND 25
  ORDER BY md5(g.zip_prefix || 'olist03-pilot') LIMIT 25
), points AS (
  SELECT DISTINCT s.zip_prefix,v.geolocation_lat AS lat,v.geolocation_lng AS lon
  FROM sample s JOIN stg.geolocation v ON v.geolocation_zip_code_prefix=s.zip_prefix AND v.geolocation_state=s.state
  LEFT JOIN candidate_city c ON c.original=v.geolocation_city
  WHERE v.geolocation_lat BETWEEN -90 AND 90 AND v.geolocation_lng BETWEEN -180 AND 180
    AND (s.city_normalized IS NULL OR s.city_normalized=c.normalized)
), radius AS (SELECT (rules->>'geo_radius_km')::float8 AS km FROM ops.parameters),
costs AS (
  SELECT a.zip_prefix,a.lat,a.lon,sum(core.haversine_km(a.lat,a.lon,b.lat,b.lon,r.km)) AS total_km
  FROM points a JOIN points b USING(zip_prefix) CROSS JOIN radius r
  GROUP BY a.zip_prefix,a.lat,a.lon
), medoid AS (
  SELECT DISTINCT ON(zip_prefix) zip_prefix,lat,lon FROM costs ORDER BY zip_prefix,total_km,lat,lon
)
SELECT count(*) AS pilot_prefixes,count(*) FILTER(WHERE (p.lat,p.lon)=(s.latitude,s.longitude)) AS same_representative,
       round(max(core.haversine_km(p.lat,p.lon,s.latitude,s.longitude,r.km))::numeric,6) AS max_shift_km
FROM medoid p JOIN sample s USING(zip_prefix) CROSS JOIN radius r;
