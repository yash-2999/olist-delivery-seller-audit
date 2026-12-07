-- 14 worst sellers
SELECT * FROM seller_scorecard WHERE known_orders>=30 ORDER BY late_rate DESC,known_orders DESC,seller_id LIMIT 10;
