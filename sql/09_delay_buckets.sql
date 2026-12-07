-- 09 delay buckets
SELECT delay_bucket,COUNT(*) AS orders,COUNT(review_score) AS reviewed_orders,AVG(review_score) AS avg_review FROM fact_orders GROUP BY delay_bucket ORDER BY CASE delay_bucket WHEN 'On time' THEN 0 WHEN '1-3' THEN 1 WHEN '4-7' THEN 2 WHEN '8-14' THEN 3 WHEN '15+' THEN 4 ELSE 5 END;
