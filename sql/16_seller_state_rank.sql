-- 16 seller state rank
SELECT *,DENSE_RANK() OVER (PARTITION BY seller_state ORDER BY late_rate DESC) AS state_risk_rank FROM seller_scorecard WHERE known_orders>=30 ORDER BY seller_state,state_risk_rank,seller_id;
