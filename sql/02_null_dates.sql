-- 02 null dates
SELECT COUNT(*) AS orders, SUM(order_purchase_timestamp IS NULL) AS missing_purchase,SUM(order_delivered_customer_date IS NULL) AS missing_delivered,SUM(order_estimated_delivery_date IS NULL) AS missing_estimate,SUM(order_approved_at IS NULL) AS missing_approval,SUM(order_delivered_carrier_date IS NULL) AS missing_carrier FROM orders;
