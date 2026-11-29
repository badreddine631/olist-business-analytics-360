INSERT INTO ops.row_issue (run_id,source_table,source_record_no,rule_id,severity,disposition)
SELECT load_run_id,'orders',source_record_no,'TR-09:'||flag,
       CASE WHEN flag='delivery_status_conflict' OR flag LIKE '%before%' THEN 'high' ELSE 'low' END,'retain'
FROM stg.orders JOIN mart.order_fact USING (order_id)
CROSS JOIN LATERAL unnest(order_quality_flags) AS f(flag)
UNION ALL
SELECT load_run_id,'order_items',source_record_no,'TR-10:'||flag,'medium','retain'
FROM stg.order_items AS i JOIN core.orders AS o USING (order_id)
CROSS JOIN (SELECT max(purchased_at) AS cutoff FROM core.orders) AS b
CROSS JOIN LATERAL (VALUES
    ('limit_before_purchase', i.shipping_limit_date<o.purchased_at),
    ('limit_before_approval', i.shipping_limit_date<o.approved_at),
    ('limit_gt_90_days', i.shipping_limit_date>o.purchased_at+interval '90 days'),
    ('limit_after_last_purchase',i.shipping_limit_date>b.cutoff)
) AS s(flag,affected) WHERE affected
UNION ALL
SELECT load_run_id,'products',source_record_no,
       CASE WHEN p.product_category_name IS NULL THEN 'TR-07:category_missing' ELSE 'TR-07:translation_missing' END,
       'low','retain'
FROM stg.products AS p LEFT JOIN core.category AS c ON p.product_category_name=c.category_code
WHERE c.category_label_en IS NULL
UNION ALL
SELECT load_run_id,'closed_deals',source_record_no,'TR-16:'||flag,'medium','retain'
FROM stg.closed_deals AS s JOIN core.deal AS d USING (mql_id)
CROSS JOIN LATERAL (VALUES
    ('seller_unmatched',d.seller_id_linked IS NULL),
    (d.deal_timing_state,d.deal_timing_state<>'valid')
) AS v(flag,affected) WHERE affected
UNION ALL
SELECT load_run_id,'reviews',source_record_no,'TR-11:review_time_invalid','medium','retain'
FROM stg.reviews WHERE review_answer_timestamp < review_creation_date
UNION ALL
SELECT load_run_id,'customers',source_record_no,'TR-08:prefix_unmatched','medium','retain'
FROM stg.customers AS s LEFT JOIN core.geo_prefix AS g ON s.customer_zip_code_prefix=g.zip_prefix
WHERE g.zip_prefix IS NULL
UNION ALL
SELECT load_run_id,'sellers',source_record_no,'TR-08:prefix_unmatched','medium','retain'
FROM stg.sellers AS s LEFT JOIN core.geo_prefix AS g ON s.seller_zip_code_prefix=g.zip_prefix
WHERE g.zip_prefix IS NULL;
