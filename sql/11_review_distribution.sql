-- 11 review distribution
SELECT delay_bucket,review_score,COUNT(*) AS reviews,1.0*COUNT(*)/SUM(COUNT(*)) OVER (PARTITION BY delay_bucket) AS share FROM fact_orders WHERE review_score IS NOT NULL GROUP BY delay_bucket,review_score;
