-- 07 state delivery
SELECT customer_state,COUNT(*) AS orders,COUNT(is_late) AS known_orders,SUM(is_late) AS late_orders,AVG(is_late) AS late_rate,AVG(delivery_days) AS avg_delivery_days FROM fact_orders GROUP BY customer_state ORDER BY late_rate DESC;
