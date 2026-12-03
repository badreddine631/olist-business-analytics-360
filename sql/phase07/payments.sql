SELECT p.order_id,p.payment_sequential,p.purchase_on,p.status,
       COALESCE(p.payment_type,'unknown') AS method,p.payment_installments AS installments,p.payment_value AS value
FROM mart.payment p JOIN core.orders o USING(order_id) JOIN core.customer c USING(customer_id)
WHERE p.purchase_on >= %(start)s::date AND p.purchase_on < %(end)s::date
  AND (%(uf)s::text IS NULL OR c.state=%(uf)s)
  AND (%(status)s::text IS NULL OR p.status=%(status)s)
  AND (%(payment_method)s::text IS NULL OR p.payment_type=%(payment_method)s)
ORDER BY p.order_id COLLATE "C",p.payment_sequential
