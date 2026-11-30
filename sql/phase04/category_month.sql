SELECT date_trunc('month',i.purchase_on)::date AS month,i.category_code AS label,
       t.category_label_en AS translation,count(*) AS units,
       count(i.price) FILTER(WHERE i.price>=0) AS priced_units,
       sum(i.price) FILTER(WHERE i.price>=0) AS gmv,
       sum(i.freight_value) FILTER(WHERE i.freight_value>=0) AS freight,
       count(DISTINCT i.buyer_id) AS contributors,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY i.price::double precision)
         FILTER(WHERE i.price>=0) AS p50,
       percentile_cont(0.9) WITHIN GROUP (ORDER BY i.price::double precision)
         FILTER(WHERE i.price>=0) AS p90
FROM selected_items i LEFT JOIN core.category t USING(category_code)
WHERE i.status='delivered' GROUP BY 1,2,3 ORDER BY 1,i.category_code COLLATE "C"
