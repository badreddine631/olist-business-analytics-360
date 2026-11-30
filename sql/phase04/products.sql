SELECT i.product_id,i.category_code AS label,count(*) AS units,
       count(i.price) FILTER(WHERE i.price>=0) AS priced_units,
       sum(i.price) FILTER(WHERE i.price>=0) AS gmv,
       count(DISTINCT i.buyer_id) AS contributors,
       max(i.product_weight_g) AS weight_g,
       max(i.product_length_cm) AS length_cm,max(i.product_height_cm) AS height_cm,max(i.product_width_cm) AS width_cm
FROM selected_items i WHERE i.status='delivered' GROUP BY 1,2 ORDER BY i.product_id COLLATE "C"
