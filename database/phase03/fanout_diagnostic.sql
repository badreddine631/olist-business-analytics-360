WITH scope AS (SELECT order_id FROM mart.order_fact WHERE payment_delta_brl IS NOT NULL),
diagnostic AS (
  SELECT count(*) AS n,sum(i.price+i.freight_value) AS items_brl,sum(p.payment_value) AS payments_brl
  FROM scope JOIN core.order_item i USING(order_id) JOIN core.payment p USING(order_id)
  LEFT JOIN core.review r USING(order_id)
)
SELECT (SELECT count(*) FROM scope) AS common_orders,n AS naive_join_rows, items_brl AS naive_items_brl,
       payments_brl AS naive_payments_brl FROM diagnostic;
