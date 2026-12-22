SELECT city, ROUND(SUM(gmv - refund), 2) AS net_gmv
FROM 'data/orders_clean.csv'
WHERE since_launch
GROUP BY city
ORDER BY net_gmv DESC;