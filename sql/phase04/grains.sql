-- Shared scoped grains. purchase_on attributes to the order's purchase date.
WITH selected_orders AS MATERIALIZED (
  SELECT o.order_id,c.customer_unique_id AS buyer_id,c.state AS buyer_state,o.status,
         o.purchased_at::date AS purchase_on
  FROM core.orders o JOIN core.customer c USING(customer_id)
  WHERE o.purchased_at >= %(start)s::date AND o.purchased_at < %(end)s::date
    AND (%(uf)s::text IS NULL OR c.state=%(uf)s::text)
    AND (%(status)s::text IS NULL OR o.status=%(status)s::text)
), selected_items AS MATERIALIZED (
  SELECT i.order_id, i.order_item_id, i.product_id, i.seller_id, i.price,i.freight_value,
         p.category_code,p.product_weight_g,p.product_length_cm,p.product_height_cm,p.product_width_cm,
         o.purchase_on,o.buyer_id,o.buyer_state,o.status
  FROM selected_orders o JOIN core.order_item i USING(order_id) JOIN core.product p USING(product_id)
  WHERE (%(seller)s::text IS NULL OR i.seller_id=%(seller)s::text)
    AND (%(product)s::text IS NULL OR i.product_id=%(product)s::text)
    AND (%(category)s::text IS NULL OR p.category_code=%(category)s::text)
), associated_orders AS (
  SELECT o.* FROM selected_orders o
  WHERE NOT %(item_filter)s::boolean OR EXISTS (SELECT 1 FROM selected_items i WHERE i.order_id=o.order_id)
), complete_carts AS (
  SELECT order_id,sum(price+freight_value) AS amount
  FROM selected_items WHERE status='delivered'
  GROUP BY order_id
  HAVING bool_and(coalesce(price>=0 AND freight_value>=0,false))
)
