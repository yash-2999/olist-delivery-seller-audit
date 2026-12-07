-- 15 category performance
SELECT category,COUNT(*) AS orders,COUNT(is_late) AS known_orders,SUM(is_late) AS late_orders,AVG(is_late) AS late_rate,AVG(review_score) AS avg_review,ROUND(SUM(revenue),2) AS revenue FROM category_orders GROUP BY category ORDER BY late_rate DESC;
