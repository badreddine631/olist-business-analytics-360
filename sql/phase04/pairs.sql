, basket AS MATERIALIZED (
  SELECT DISTINCT order_id,product_id,buyer_id FROM selected_items WHERE status='delivered'
), frequency AS (
  SELECT product_id,count(*) AS n FROM basket GROUP BY 1
), grouped_pairs AS (
  SELECT a.product_id AS a,b.product_id AS b,count(*) AS together,count(DISTINCT a.buyer_id) AS contributors
  FROM basket a JOIN basket b ON a.order_id=b.order_id AND a.product_id COLLATE "C"<b.product_id COLLATE "C"
  GROUP BY 1,2
)
SELECT g.*,fa.n AS n_a,fb.n AS n_b FROM grouped_pairs g
JOIN frequency fa ON g.a=fa.product_id JOIN frequency fb ON g.b=fb.product_id ORDER BY 1,2
