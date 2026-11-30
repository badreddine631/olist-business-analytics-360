SELECT split.dimension,split.label,count(*) AS units,count(DISTINCT i.buyer_id) AS contributors,
       count(i.price) FILTER (WHERE i.price>=0) AS priced_units,
       sum(i.price) FILTER(WHERE i.price>=0) AS gmv,
       sum(i.freight_value) FILTER(WHERE i.freight_value>=0) AS freight
FROM selected_items i CROSS JOIN LATERAL (VALUES ('seller',i.seller_id::text),
        ('category',i.category_code::text),('uf',i.buyer_state::text)) split(dimension,label)
WHERE i.status='delivered' GROUP BY 1,2 ORDER BY 1,2
