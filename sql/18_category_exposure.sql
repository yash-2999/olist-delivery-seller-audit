-- 18 category exposure
SELECT category,SUM(CASE WHEN is_late=1 AND review_score<=2 THEN 1 ELSE 0 END) AS exposed_orders,ROUND(SUM(revenue_at_risk),2) AS revenue_at_risk FROM category_orders GROUP BY category ORDER BY revenue_at_risk DESC;
