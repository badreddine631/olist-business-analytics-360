WITH scoped AS MATERIALIZED (
    SELECT o.order_id,o.status,o.purchased_at::date AS purchase_on
    FROM core.orders o JOIN core.customer c USING(customer_id)
    WHERE o.purchased_at >= %(start)s::date AND o.purchased_at < %(end)s::date
      AND (%(uf)s::text IS NULL OR c.state=%(uf)s)
      AND (%(status)s::text IS NULL OR o.status=%(status)s)
),
baskets AS (
    SELECT i.order_id, bool_and(i.price IS NOT NULL AND i.freight_value IS NOT NULL AND
                i.price>=0 AND i.freight_value>=0) AS complete_basket
    FROM core.order_item i JOIN scoped s USING(order_id)
    GROUP BY i.order_id
)
SELECT s.purchase_on,s.status,f.item_rows,f.payment_rows,f.item_price_brl,f.freight_brl,
       f.item_total_brl,f.payment_total_brl,f.payment_delta_brl,f.reconciliation_state,
       COALESCE(b.complete_basket AND s.status='delivered',false) AS is_u
FROM scoped s JOIN mart.order_fact f USING(order_id)
LEFT JOIN baskets b USING(order_id)
