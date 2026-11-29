-- Independent sums at line grain, using the same complete order set for both sources.
WITH i AS (
    SELECT order_id FROM stg.order_items GROUP BY order_id HAVING count(*)=count(price+freight_value)
), p AS (
    SELECT order_id FROM stg.payments GROUP BY order_id HAVING count(*)=count(payment_value)
), scope AS MATERIALIZED (
    SELECT o.order_id,o.order_status AS status,date_trunc('month',o.order_purchase_timestamp)::date AS month
    FROM stg.orders AS o JOIN i USING (order_id) JOIN p USING (order_id)
), item_check AS (
    SELECT s.status,s.month,sum(v.price+v.freight_value) AS total
    FROM scope AS s JOIN stg.order_items AS v USING (order_id) GROUP BY s.status,s.month
), payment_check AS (
    SELECT s.status,s.month,sum(v.payment_value) AS total
    FROM scope AS s JOIN stg.payments AS v USING (order_id) GROUP BY s.status,s.month
), raw_counts AS (
    SELECT status,month,count(*) AS n FROM scope GROUP BY status,month
), mart_totals AS (
    SELECT status,date_trunc('month',purchase_on)::date AS month,count(*) AS n,
           sum(item_total_brl) AS item_brl,sum(payment_total_brl) AS payment_brl
    FROM mart.order_fact WHERE payment_delta_brl IS NOT NULL
    GROUP BY status,date_trunc('month',purchase_on)::date
)
SELECT status,month,r.n AS source_orders,m.n AS mart_orders,i.total AS source_items_brl,
       m.item_brl AS mart_items_brl,p.total AS source_payments_brl,m.payment_brl AS mart_payments_brl,
       m.n-r.n AS order_difference,m.item_brl-i.total AS item_difference_brl,
       m.payment_brl-p.total AS payment_difference_brl
FROM raw_counts AS r JOIN item_check AS i USING (status,month)
JOIN payment_check AS p USING (status,month)
FULL JOIN mart_totals AS m USING (status,month)
ORDER BY status,month;
