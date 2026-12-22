SELECT ROUND(100 * AVG(is_night::INT), 2) AS night_share_pct
FROM 'data/orders_clean.csv'
WHERE since_launch;