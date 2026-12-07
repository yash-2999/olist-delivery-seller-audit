-- 06 monthly trend
SELECT purchase_month,COUNT(*) AS orders,COUNT(is_late) AS known_orders,SUM(is_late) AS late_orders,AVG(is_late) AS late_rate,ROUND(SUM(revenue),2) AS revenue FROM fact_orders GROUP BY purchase_month ORDER BY purchase_month;
