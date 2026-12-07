-- 08 estimated actual
SELECT customer_state,COUNT(*) AS comparable_orders,AVG(estimated_days) AS estimated_days,AVG(delivery_days) AS actual_days,AVG(signed_delay_days) AS average_gap FROM fact_orders WHERE estimated_days IS NOT NULL AND delivery_days IS NOT NULL GROUP BY customer_state ORDER BY average_gap DESC;
