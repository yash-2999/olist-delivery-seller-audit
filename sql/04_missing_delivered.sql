-- 04 missing delivered
SELECT COUNT(*) AS delivered_status, SUM(JULIANDAY(order_delivered_customer_date) IS NULL) AS excluded_missing_delivery FROM orders WHERE order_status='delivered';
