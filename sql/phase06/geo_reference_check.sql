SELECT zip_prefix,state,city_normalized,latitude,longitude,p90_distance_km,geo_quality,
       source_rows,distinct_points,city_ambiguous
FROM core.geo_prefix ORDER BY zip_prefix
