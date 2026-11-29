-- Grant a fixed planning-statistics operation without granting table maintenance broadly.
CREATE PROCEDURE ops.refresh_publish_statistics()
LANGUAGE plpgsql SECURITY DEFINER SET search_path TO pg_catalog
AS $sql$
BEGIN
    ANALYZE ops.parameters;
    ANALYZE core.orders;
    ANALYZE core.order_item;
    ANALYZE core.order_seller;
    ANALYZE core.payment;
    ANALYZE core.review;
    ANALYZE core.geo_prefix;
END;
$sql$;
REVOKE ALL ON PROCEDURE ops.refresh_publish_statistics() FROM PUBLIC;
GRANT EXECUTE ON PROCEDURE ops.refresh_publish_statistics() TO olist_loader;
