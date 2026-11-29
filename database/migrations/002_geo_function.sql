CREATE FUNCTION core.haversine_km(
    lat_a double precision, lon_a double precision, lat_b double precision,
    lon_b double precision, radius double precision
) RETURNS double precision
LANGUAGE sql IMMUTABLE STRICT PARALLEL SAFE
SET search_path TO pg_catalog
RETURN 2.0 * radius * asin(least(1.0, sqrt(
    sin(radians(lat_b - lat_a) / 2.0)^2
    + cos(radians(lat_a)) * cos(radians(lat_b)) * sin(radians(lon_b - lon_a) / 2.0)^2
)));
REVOKE ALL ON FUNCTION core.haversine_km(double precision,double precision,double precision,double precision,double precision) FROM PUBLIC;
