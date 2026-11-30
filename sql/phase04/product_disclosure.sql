, classified AS (
 SELECT product_id,label FROM unnest(%(product_ids)s::text[], %(labels)s::text[]) AS m(product_id,label)
)
SELECT c.label,count(DISTINCT i.buyer_id) AS contributors
FROM classified c JOIN selected_items i USING(product_id)
WHERE i.status='delivered'
GROUP BY 1 ORDER BY 1
