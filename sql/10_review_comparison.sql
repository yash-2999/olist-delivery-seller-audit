-- 10 review comparison
SELECT CASE is_late WHEN 0 THEN 'On time' ELSE 'Late' END AS delivery_status, COUNT(*) AS orders,COUNT(review_score) AS reviewed_orders,AVG(review_score) AS avg_review,AVG(CASE WHEN review_score IS NOT NULL THEN review_score<=2 END) AS low_review_rate FROM fact_orders WHERE is_late IS NOT NULL GROUP BY is_late ORDER BY is_late;
