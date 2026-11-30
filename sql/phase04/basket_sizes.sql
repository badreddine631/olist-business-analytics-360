, sizes AS (
 SELECT order_id,count(DISTINCT product_id) AS distinct_products, count(*) AS lines
 FROM selected_items WHERE status='delivered' GROUP BY order_id
)
SELECT distinct_products,count(*) AS baskets,sum(lines)::bigint AS lines
FROM sizes GROUP BY 1 ORDER BY 1
