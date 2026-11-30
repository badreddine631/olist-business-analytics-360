SELECT CASE WHEN i.category_code IS NULL THEN 'missing_category'
            WHEN t.category_label_en IS NULL THEN 'missing_translation'
            ELSE 'translated' END AS scope,
       count(*) AS units,count(i.price) FILTER(WHERE i.price>=0) AS priced_units,
       sum(i.price) FILTER(WHERE i.price>=0) AS gmv,count(DISTINCT i.buyer_id) AS contributors
FROM selected_items i LEFT JOIN core.category t USING(category_code)
WHERE i.status='delivered'
GROUP BY 1 ORDER BY 1
