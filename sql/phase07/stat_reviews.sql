SELECT r.order_id,r.review_score
FROM mart.review r
WHERE r.status='delivered' AND r.score_valid AND r.purchase_on >= %(start)s::date AND r.purchase_on < %(end)s::date
ORDER BY r.order_id COLLATE "C",r.review_id COLLATE "C"
