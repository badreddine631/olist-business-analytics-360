-- Fixed dependency order. Parent records are inserted before children.
INSERT INTO core.buyer
SELECT DISTINCT customer_unique_id FROM stg.customers WHERE customer_unique_id IS NOT NULL;
INSERT INTO core.category
WITH labels AS (
    SELECT product_category_name FROM stg.products WHERE product_category_name IS NOT NULL
    UNION SELECT product_category_name FROM stg.category_translation
)
SELECT labels.product_category_name, t.product_category_name_english
FROM labels LEFT JOIN stg.category_translation AS t USING (product_category_name);
INSERT INTO core.customer
SELECT customer_id, customer_unique_id, customer_zip_code_prefix, customer_city, customer_state
FROM stg.customers;
INSERT INTO core.seller
SELECT seller_id, seller_zip_code_prefix, seller_city, seller_state FROM stg.sellers;
INSERT INTO core.product
SELECT product_id, product_category_name, product_name_lenght, product_description_lenght,
       product_photos_qty, product_weight_g, product_length_cm, product_height_cm, product_width_cm
FROM stg.products;
INSERT INTO core.orders
SELECT order_id, customer_id, order_status, order_purchase_timestamp, order_approved_at,
       order_delivered_carrier_date, order_delivered_customer_date, order_estimated_delivery_date
FROM stg.orders;
INSERT INTO core.order_item
SELECT order_id, order_item_id, product_id, seller_id, shipping_limit_date, price, freight_value
FROM stg.order_items;
INSERT INTO core.payment
SELECT order_id, payment_sequential, payment_type, payment_installments, payment_value FROM stg.payments;
INSERT INTO core.review
SELECT review_id, order_id, review_score, review_comment_title IS NOT NULL,
       review_comment_message IS NOT NULL, review_creation_date, review_answer_timestamp
FROM stg.reviews;
INSERT INTO core.order_seller
SELECT order_id, seller_id, count(*)::integer FROM core.order_item GROUP BY order_id, seller_id;
INSERT INTO core.lead SELECT mql_id, first_contact_date, landing_page_id, origin FROM stg.leads;
INSERT INTO core.deal
SELECT d.mql_id, d.seller_id, d.sdr_id, d.sr_id, d.won_date, d.business_segment, d.lead_type,
       d.lead_behaviour_profile, d.has_company, d.has_gtin, d.average_stock, d.business_type,
       d.declared_product_catalog_size, d.declared_monthly_revenue, s.seller_id,
       CASE WHEN d.won_date IS NULL OR l.first_contact_on IS NULL THEN 'missing_date'
            WHEN d.won_date::date < l.first_contact_on THEN 'before_contact' ELSE 'valid' END,
       CASE WHEN d.declared_monthly_revenue IS NULL THEN 'missing'
            WHEN d.declared_monthly_revenue = 0 THEN 'zero_observed'
            WHEN d.declared_monthly_revenue > 0 THEN 'positive_observed' ELSE 'negative' END
FROM stg.closed_deals AS d
JOIN core.lead AS l USING (mql_id)
LEFT JOIN core.seller AS s ON d.seller_id = s.seller_id;

INSERT INTO core.calendar
WITH edges AS (
    SELECT min(purchased_at)::date AS first, max(purchased_at)::date AS last FROM core.orders
    UNION ALL SELECT min(approved_at)::date, max(approved_at)::date FROM core.orders
    UNION ALL SELECT min(carrier_at)::date, max(carrier_at)::date FROM core.orders
    UNION ALL SELECT min(delivered_at)::date, max(delivered_at)::date FROM core.orders
    UNION ALL SELECT min(promised_at)::date, max(promised_at)::date FROM core.orders
    UNION ALL SELECT min(created_at)::date, max(created_at)::date FROM core.review
    UNION ALL SELECT min(answered_at)::date, max(answered_at)::date FROM core.review
    UNION ALL SELECT min(first_contact_on), max(first_contact_on) FROM core.lead
    UNION ALL SELECT min(won_at)::date, max(won_at)::date FROM core.deal
    UNION ALL SELECT (rules->>'purchase_start')::date, (rules->>'deal_observation_end')::date
              FROM ops.parameters
), bounds AS (SELECT min(first) AS first, max(last) AS last FROM edges)
SELECT day, date_trunc('month', day)::date, extract(year FROM day)::smallint,
       extract(month FROM day)::smallint
FROM bounds CROSS JOIN LATERAL generate_series(first::timestamp,last::timestamp,interval '1 day') AS d(day);
