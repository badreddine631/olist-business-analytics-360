-- Phase 03 physical tables. Executed by the checksum-managed migration runner.
CREATE SCHEMA stg;
CREATE SCHEMA core;
CREATE SCHEMA mart;
CREATE SCHEMA consume;

CREATE TABLE ops.load_run (
    run_id bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    release_key text NOT NULL,
    source_zip_sha256 text NOT NULL,
    rule_version text NOT NULL,
    status text NOT NULL,
    started_at timestamp with time zone NOT NULL,
    finished_at timestamp with time zone,
    counts jsonb,
    PRIMARY KEY (run_id),
    CHECK (release_key ~ '^[0-9a-f]{64}$'),
    CHECK (source_zip_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (status IN ('running','failed','passed','unchanged')),
    CHECK ((status = 'running') = (finished_at IS NULL)),
    CHECK (finished_at IS NULL OR finished_at >= started_at)
);
COMMENT ON TABLE ops.load_run IS 'Intento de carga del release';

CREATE TABLE ops.active_release (
    singleton boolean NOT NULL,
    run_id bigint NOT NULL,
    PRIMARY KEY (singleton),
    FOREIGN KEY (run_id) REFERENCES ops.load_run (run_id),
    CHECK (singleton IS TRUE)
);
COMMENT ON TABLE ops.active_release IS 'Puntero al único release publicado localmente';

CREATE TABLE ops.row_issue (
    run_id bigint NOT NULL,
    source_table text NOT NULL,
    source_record_no bigint NOT NULL,
    rule_id text NOT NULL,
    severity text NOT NULL,
    disposition text NOT NULL,
    PRIMARY KEY (run_id, source_table, source_record_no, rule_id),
    FOREIGN KEY (run_id) REFERENCES ops.load_run (run_id),
    CHECK (severity IN ('critical','high','medium','low')),
    CHECK (disposition IN ('retain','quarantine','abort')),
    CHECK (source_record_no >= 0)
);
COMMENT ON TABLE ops.row_issue IS 'Una regla detectada por registro de un intento';

CREATE TABLE stg.customers (
    customer_id text,
    customer_unique_id text,
    customer_zip_code_prefix varchar(5),
    customer_city text,
    customer_state varchar(2),
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.customers IS 'Registro de cliente asignado al pedido con ordinal de origen';

CREATE TABLE stg.geolocation (
    geolocation_zip_code_prefix varchar(5),
    geolocation_lat double precision,
    geolocation_lng double precision,
    geolocation_city text,
    geolocation_state varchar(2),
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.geolocation IS 'Observación geográfica de prefijo con ordinal de origen';

CREATE TABLE stg.order_items (
    order_id text,
    order_item_id integer,
    product_id text,
    seller_id text,
    shipping_limit_date timestamp(0) without time zone,
    price numeric(16,2),
    freight_value numeric(16,2),
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.order_items IS 'Ítem de pedido con ordinal de origen';

CREATE TABLE stg.payments (
    order_id text,
    payment_sequential integer,
    payment_type text,
    payment_installments integer,
    payment_value numeric(16,2),
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.payments IS 'Registro de pago de pedido con ordinal de origen';

CREATE TABLE stg.reviews (
    review_id text,
    order_id text,
    review_score integer,
    review_comment_title text,
    review_comment_message text,
    review_creation_date timestamp(0) without time zone,
    review_answer_timestamp timestamp(0) without time zone,
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.reviews IS 'Registro de reseña vinculado a pedido con ordinal de origen';

CREATE TABLE stg.orders (
    order_id text,
    customer_id text,
    order_status text,
    order_purchase_timestamp timestamp(0) without time zone,
    order_approved_at timestamp(0) without time zone,
    order_delivered_carrier_date timestamp(0) without time zone,
    order_delivered_customer_date timestamp(0) without time zone,
    order_estimated_delivery_date timestamp(0) without time zone,
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.orders IS 'Pedido con ordinal de origen';

CREATE TABLE stg.products (
    product_id text,
    product_category_name text,
    product_name_lenght integer,
    product_description_lenght integer,
    product_photos_qty integer,
    product_weight_g integer,
    product_length_cm integer,
    product_height_cm integer,
    product_width_cm integer,
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.products IS 'Producto con ordinal de origen';

CREATE TABLE stg.sellers (
    seller_id text,
    seller_zip_code_prefix varchar(5),
    seller_city text,
    seller_state varchar(2),
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.sellers IS 'Vendedor con ordinal de origen';

CREATE TABLE stg.category_translation (
    product_category_name text,
    product_category_name_english text,
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.category_translation IS 'Entrada de traducción con ordinal de origen';

CREATE TABLE stg.closed_deals (
    mql_id text,
    seller_id text,
    sdr_id text,
    sr_id text,
    won_date timestamp(0) without time zone,
    business_segment text,
    lead_type text,
    lead_behaviour_profile text,
    has_company boolean,
    has_gtin boolean,
    average_stock text,
    business_type text,
    declared_product_catalog_size integer,
    declared_monthly_revenue numeric(16,2),
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.closed_deals IS 'Acuerdo ganado observado con ordinal de origen';

CREATE TABLE stg.leads (
    mql_id text,
    first_contact_date date,
    landing_page_id text,
    origin text,
    load_run_id bigint NOT NULL,
    source_file_sha256 text NOT NULL,
    source_record_no bigint NOT NULL,
    parse_state text NOT NULL,
    PRIMARY KEY (load_run_id, source_record_no),
    FOREIGN KEY (load_run_id) REFERENCES ops.load_run (run_id),
    CHECK (source_record_no >= 1),
    CHECK (source_file_sha256 ~ '^[0-9a-f]{64}$'),
    CHECK (parse_state IN ('ok','marked','reject_candidate'))
);
COMMENT ON TABLE stg.leads IS 'Lead cualificado muestreado con ordinal de origen';

CREATE TABLE core.buyer (
    buyer_id text NOT NULL,
    PRIMARY KEY (buyer_id)
);
COMMENT ON TABLE core.buyer IS 'Comprador observado por identidad persistente';

CREATE TABLE core.calendar (
    calendar_date date NOT NULL,
    month_start date NOT NULL,
    calendar_year smallint NOT NULL,
    calendar_month smallint NOT NULL,
    PRIMARY KEY (calendar_date),
    CHECK (calendar_month BETWEEN 1 AND 12)
);
COMMENT ON TABLE core.calendar IS 'Día de calendario civil local al extracto';

CREATE TABLE core.geo_prefix (
    zip_prefix varchar(5) NOT NULL,
    state varchar(2),
    city_normalized text,
    latitude double precision,
    longitude double precision,
    source_rows integer NOT NULL,
    distinct_points integer NOT NULL,
    distinct_states smallint NOT NULL,
    dominant_state_share numeric(7,6),
    p90_distance_km double precision,
    geo_quality text NOT NULL,
    city_ambiguous boolean NOT NULL,
    PRIMARY KEY (zip_prefix),
    CHECK (zip_prefix ~ '^[0-9]{5}$'),
    CHECK ((latitude IS NULL) = (longitude IS NULL)),
    CHECK (latitude BETWEEN -90 AND 90 AND longitude BETWEEN -180 AND 180),
    CHECK (source_rows > 0 AND distinct_points >= 0 AND distinct_states >= 0),
    CHECK (dominant_state_share BETWEEN 0 AND 1),
    CHECK (p90_distance_km >= 0),
    CHECK (geo_quality IN ('usable','no_majority_uf','no_valid_point','dispersed','heuristic_outside')),
    CHECK (geo_quality <> 'usable' OR (latitude IS NOT NULL AND state IS NOT NULL))
);
COMMENT ON TABLE core.geo_prefix IS 'Una referencia por prefijo CEP publicado válido';

CREATE TABLE core.category (
    category_code text NOT NULL,
    category_label_en text,
    PRIMARY KEY (category_code),
    CHECK (category_code <> '')
);
COMMENT ON TABLE core.category IS 'Entrada de traducción';

CREATE TABLE core.customer (
    customer_id text NOT NULL,
    customer_unique_id text,
    zip_prefix varchar(5),
    city text,
    state varchar(2),
    PRIMARY KEY (customer_id),
    FOREIGN KEY (customer_unique_id) REFERENCES core.buyer (buyer_id)
);
COMMENT ON TABLE core.customer IS 'Registro de cliente asignado al pedido';

CREATE TABLE core.seller (
    seller_id text NOT NULL,
    zip_prefix varchar(5),
    city text,
    state varchar(2),
    PRIMARY KEY (seller_id)
);
COMMENT ON TABLE core.seller IS 'Vendedor';

CREATE TABLE core.product (
    product_id text NOT NULL,
    category_code text,
    product_name_length integer,
    product_description_length integer,
    product_photos_qty integer,
    product_weight_g integer,
    product_length_cm integer,
    product_height_cm integer,
    product_width_cm integer,
    PRIMARY KEY (product_id),
    FOREIGN KEY (category_code) REFERENCES core.category (category_code)
);
COMMENT ON TABLE core.product IS 'Producto';

CREATE TABLE core.orders (
    order_id text NOT NULL,
    customer_id text NOT NULL,
    status text NOT NULL,
    purchased_at timestamp(0) without time zone NOT NULL,
    approved_at timestamp(0) without time zone,
    carrier_at timestamp(0) without time zone,
    delivered_at timestamp(0) without time zone,
    promised_at timestamp(0) without time zone,
    PRIMARY KEY (order_id),
    UNIQUE (customer_id),
    FOREIGN KEY (customer_id) REFERENCES core.customer (customer_id),
    CHECK (status IN ('approved','canceled','created','delivered','invoiced','processing','shipped','unavailable'))
);
COMMENT ON TABLE core.orders IS 'Pedido';

CREATE TABLE core.order_item (
    order_id text NOT NULL,
    order_item_id integer NOT NULL,
    product_id text NOT NULL,
    seller_id text NOT NULL,
    shipping_limit_at timestamp(0) without time zone,
    price numeric(16,2),
    freight_value numeric(16,2),
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id) REFERENCES core.orders (order_id),
    FOREIGN KEY (product_id) REFERENCES core.product (product_id),
    FOREIGN KEY (seller_id) REFERENCES core.seller (seller_id),
    CHECK (order_item_id > 0)
);
COMMENT ON TABLE core.order_item IS 'Ítem de pedido';

CREATE TABLE core.payment (
    order_id text NOT NULL,
    payment_sequential integer NOT NULL,
    payment_type text,
    payment_installments integer,
    payment_value numeric(16,2),
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES core.orders (order_id),
    CHECK (payment_sequential > 0)
);
COMMENT ON TABLE core.payment IS 'Registro de pago de pedido';

CREATE TABLE core.review (
    review_id text NOT NULL,
    order_id text NOT NULL,
    review_score integer,
    title_present boolean NOT NULL,
    message_present boolean NOT NULL,
    created_at timestamp(0) without time zone,
    answered_at timestamp(0) without time zone,
    PRIMARY KEY (review_id, order_id),
    FOREIGN KEY (order_id) REFERENCES core.orders (order_id)
);
COMMENT ON TABLE core.review IS 'Registro de reseña vinculado a pedido';

CREATE TABLE core.order_seller (
    order_id text NOT NULL,
    seller_id text NOT NULL,
    item_rows integer NOT NULL,
    PRIMARY KEY (order_id, seller_id),
    FOREIGN KEY (order_id) REFERENCES core.orders (order_id),
    FOREIGN KEY (seller_id) REFERENCES core.seller (seller_id),
    CHECK (item_rows > 0)
);
COMMENT ON TABLE core.order_seller IS 'Par observado pedido-vendedor';

CREATE TABLE core.lead (
    mql_id text NOT NULL,
    first_contact_on date NOT NULL,
    landing_page_id text,
    origin text,
    PRIMARY KEY (mql_id)
);
COMMENT ON TABLE core.lead IS 'Lead cualificado muestreado';

CREATE TABLE core.deal (
    mql_id text NOT NULL,
    seller_id text,
    sdr_id text,
    sr_id text,
    won_at timestamp(0) without time zone,
    business_segment text,
    lead_type text,
    lead_behaviour_profile text,
    has_company boolean,
    has_gtin boolean,
    average_stock text,
    business_type text,
    declared_product_catalog_size integer,
    declared_monthly_revenue numeric(16,2),
    seller_id_linked text,
    deal_timing_state text NOT NULL,
    declared_revenue_state text NOT NULL,
    PRIMARY KEY (mql_id),
    FOREIGN KEY (mql_id) REFERENCES core.lead (mql_id),
    FOREIGN KEY (seller_id_linked) REFERENCES core.seller (seller_id),
    CHECK (seller_id_linked IS NULL OR seller_id_linked IS NOT DISTINCT FROM seller_id),
    CHECK (deal_timing_state IN ('valid','missing_date','before_contact')),
    CHECK (declared_revenue_state IN ('missing','zero_observed','positive_observed','negative'))
);
COMMENT ON TABLE core.deal IS 'Acuerdo ganado observado';

-- Active versioned settings are replaced in the same transaction as the data.
CREATE TABLE ops.parameters (
    singleton boolean PRIMARY KEY CHECK (singleton IS TRUE),
    rules jsonb NOT NULL CHECK (jsonb_typeof(rules) = 'object')
);
COMMENT ON TABLE ops.parameters IS 'Un conjunto activo de parámetros de cobertura, calidad y privacidad.';

CREATE INDEX run_release_status_ix ON ops.load_run (release_key, status);
CREATE INDEX customer_buyer_ix ON core.customer (customer_unique_id);
CREATE INDEX order_purchase_status_ix ON core.orders (purchased_at, status);
CREATE INDEX item_seller_order_ix ON core.order_item (seller_id, order_id);
CREATE INDEX item_product_order_ix ON core.order_item (product_id, order_id);
CREATE INDEX seller_order_ix ON core.order_seller (seller_id, order_id);
CREATE INDEX review_order_time_ix ON core.review (order_id, answered_at DESC, review_id);
CREATE INDEX lead_contact_origin_ix ON core.lead (first_contact_on, origin);
CREATE INDEX deal_link_won_ix ON core.deal (seller_id_linked, won_at);
