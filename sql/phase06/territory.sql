WITH picked AS MATERIALIZED (
  SELECT o.order_id,c.customer_unique_id AS buyer_id,c.state AS buyer_state
  FROM core.orders o JOIN core.customer c USING(customer_id)
  WHERE o.status='delivered' AND o.purchased_at>=%(start)s AND o.purchased_at<%(end)s
), optional_seller AS (
  SELECT i.order_id,i.seller_id,p.buyer_id,p.buyer_state,s.state AS seller_state,i.price,i.freight_value
  FROM core.order_item i JOIN picked p USING(order_id) JOIN core.seller s USING(seller_id)
), commercial AS (
  SELECT CASE WHEN grouping(buyer_state)=1 THEN 'global' ELSE coalesce(buyer_state,'unknown') END AS label,
         count(DISTINCT buyer_id) AS buyers,count(*) AS orders
  FROM picked GROUP BY GROUPING SETS ((buyer_state),())
), items AS (
  SELECT 'buyer' AS side,coalesce(buyer_state,'unknown') AS label,count(*) AS units,
         count(DISTINCT seller_id) AS active_sellers,count(DISTINCT order_id) AS associated_orders,
         count(DISTINCT buyer_id) AS contributors,sum(price) FILTER(WHERE price>=0) AS gmv,
         sum(freight_value) FILTER(WHERE freight_value>=0) AS freight
  FROM optional_seller GROUP BY 2
  UNION ALL
  SELECT 'seller',coalesce(seller_state,'unknown'),count(*),count(DISTINCT seller_id),count(DISTINCT order_id),
         count(DISTINCT buyer_id),sum(price) FILTER(WHERE price>=0),sum(freight_value) FILTER(WHERE freight_value>=0)
  FROM optional_seller GROUP BY 2
  UNION ALL
  SELECT 'global','global',count(*),count(DISTINCT seller_id),count(DISTINCT order_id),count(DISTINCT buyer_id),
         sum(price) FILTER(WHERE price>=0),sum(freight_value) FILTER(WHERE freight_value>=0)
  FROM optional_seller
)
SELECT items.*, CASE WHEN side<>'seller' THEN commercial.buyers END AS buyers,
       CASE WHEN side<>'seller' THEN commercial.orders END AS orders
FROM items LEFT JOIN commercial USING(label)
ORDER BY 1,2
