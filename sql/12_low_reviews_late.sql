-- 12 low reviews late
SELECT COUNT(*) AS low_reviews,COUNT(is_late) AS known_status_low_reviews,SUM(is_late) AS late_low_reviews,AVG(is_late) AS share_late FROM fact_orders WHERE review_score<=2;
