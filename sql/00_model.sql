-- SQLite 3.25+; dates are ISO timestamps, money in BRL.
CREATE VIEW review_one AS
WITH ranked AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_answer_timestamp DESC, review_creation_date DESC, review_id DESC, review_score DESC) AS rn FROM order_reviews WHERE review_score BETWEEN 1 AND 5)
SELECT order_id, review_score FROM ranked WHERE rn=1;
CREATE VIEW payment_one AS SELECT order_id, ROUND(SUM(payment_value),2) AS payment_total FROM order_payments GROUP BY order_id;
CREATE VIEW item_one AS SELECT order_id, ROUND(SUM(price),2) AS item_price, ROUND(SUM(freight_value),2) AS freight, ROUND(SUM(price+freight_value),2) AS revenue FROM order_items GROUP BY order_id;
CREATE VIEW fact_orders AS
WITH base AS (SELECT o.order_id, o.customer_id, c.customer_unique_id, COALESCE(c.customer_state,'unknown') AS customer_state, COALESCE(c.customer_city,'unknown') AS customer_city,
 o.order_purchase_timestamp AS purchase_ts, o.order_delivered_customer_date AS delivered_ts, o.order_estimated_delivery_date AS estimated_ts,
 DATE(o.order_purchase_timestamp) AS purchase_date, STRFTIME('%Y-%m',o.order_purchase_timestamp) AS purchase_month,
 JULIANDAY(o.order_delivered_customer_date)-JULIANDAY(o.order_purchase_timestamp) AS delivery_days,
 JULIANDAY(o.order_estimated_delivery_date)-JULIANDAY(o.order_purchase_timestamp) AS estimated_days,
 JULIANDAY(o.order_delivered_customer_date)-JULIANDAY(o.order_estimated_delivery_date) AS signed_delay_days,
 CASE WHEN JULIANDAY(o.order_estimated_delivery_date) IS NULL THEN NULL WHEN JULIANDAY(o.order_delivered_customer_date)>JULIANDAY(o.order_estimated_delivery_date) THEN 1 ELSE 0 END AS is_late,
 CASE WHEN JULIANDAY(o.order_estimated_delivery_date) IS NULL THEN NULL WHEN DATE(o.order_delivered_customer_date)>DATE(o.order_estimated_delivery_date) THEN 1 ELSE 0 END AS calendar_late,
 r.review_score, i.item_price, i.freight, i.revenue, p.payment_total
 FROM orders o LEFT JOIN customers c ON o.customer_id=c.customer_id LEFT JOIN review_one r ON o.order_id=r.order_id LEFT JOIN item_one i ON o.order_id=i.order_id LEFT JOIN payment_one p ON o.order_id=p.order_id
 WHERE o.order_status='delivered' AND JULIANDAY(o.order_delivered_customer_date) IS NOT NULL)
SELECT *, CASE WHEN is_late=1 THEN signed_delay_days END AS delay_days,
 CASE WHEN is_late IS NULL THEN 'Unknown' WHEN is_late=0 THEN 'On time' WHEN signed_delay_days<=3 THEN '1-3' WHEN signed_delay_days<=7 THEN '4-7' WHEN signed_delay_days<=14 THEN '8-14' ELSE '15+' END AS delay_bucket,
 CASE WHEN is_late=1 AND review_score<=2 THEN revenue ELSE 0 END AS revenue_at_risk FROM base;
CREATE VIEW fact_items AS SELECT f.order_id, f.purchase_date, f.purchase_month, f.customer_state, f.is_late, f.review_score, i.order_item_id, i.seller_id, COALESCE(s.seller_state,'unknown') AS seller_state, COALESCE(t.product_category_name_english,'unknown') AS category, i.price, i.freight_value, ROUND(i.price+i.freight_value,2) AS revenue, CASE WHEN f.is_late=1 AND f.review_score<=2 THEN ROUND(i.price+i.freight_value,2) ELSE 0 END AS revenue_at_risk FROM fact_orders f JOIN order_items i ON f.order_id=i.order_id LEFT JOIN sellers s ON i.seller_id=s.seller_id LEFT JOIN products p ON i.product_id=p.product_id LEFT JOIN category_name_translation t ON p.product_category_name=t.product_category_name;
CREATE VIEW seller_orders AS SELECT seller_id,seller_state,order_id,MAX(is_late) AS is_late,MAX(review_score) AS review_score,ROUND(SUM(revenue),2) AS revenue,ROUND(SUM(revenue_at_risk),2) AS revenue_at_risk FROM fact_items GROUP BY seller_id,seller_state,order_id;
CREATE VIEW category_orders AS SELECT category,order_id,MAX(is_late) AS is_late,MAX(review_score) AS review_score,ROUND(SUM(revenue),2) AS revenue,ROUND(SUM(revenue_at_risk),2) AS revenue_at_risk FROM fact_items GROUP BY category,order_id;
CREATE VIEW seller_scorecard AS SELECT seller_id,seller_state,COUNT(*) AS orders,COUNT(is_late) AS known_orders,SUM(is_late) AS late_orders,AVG(is_late) AS late_rate,AVG(review_score) AS avg_review,ROUND(SUM(revenue),2) AS revenue FROM seller_orders GROUP BY seller_id,seller_state;
